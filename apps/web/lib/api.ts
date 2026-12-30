/**
 * Typed fetch client for the AP Invoice API — via the same-origin
 * BFF proxy (Phase 4a, FR-16 option (b)).
 *
 * The browser NEVER calls the API directly and NEVER holds a token:
 * every call goes to `/api/bff/<api-path>`, and the route handler
 * reads the access token from the HttpOnly session cookie (server
 * side) and forwards it as a Bearer token. There is no
 * `document.cookie` token handling anywhere in this file any more —
 * the previous `ap_token` cookie (JS-readable, `SameSite=Lax`,
 * session-lived) is gone; the session lives in HttpOnly cookies the
 * server sets, and the only cookie this file reads is the
 * double-submit CSRF token `ap_csrf` (JS-readable by design: the
 * client must send it as the `X-CSRF-Token` header on mutations).
 * Never store a token in localStorage.
 */

import type {
  ApiException,
  AuditEvent,
  Contract,
  GoodsReceipt,
  Invoice,
  Me,
  MetricsSummary,
  Page,
  PurchaseOrder,
  Settings,
  Vendor,
} from "./types";

/** Same-origin BFF proxy base (see app/api/bff/[...path]/route.ts). */
const BFF_BASE = "/api/bff";

/** CSRF cookie (double-submit token, JS-readable by design). */
export const CSRF_COOKIE = "ap_csrf";

/** Read the double-submit CSRF token, or null when absent. */
export function getCsrfToken(): string | null {
  if (typeof document === "undefined") return null;
  const match = document.cookie
    .split(";")
    .map((c) => c.trim())
    .find((c) => c.startsWith(`${CSRF_COOKIE}=`));
  return match ? decodeURIComponent(match.slice(CSRF_COOKIE.length + 1)) : null;
}

/** Error matching the API.md §6 envelope. */
export class ApiError extends Error {
  code: string;
  status: number;
  requestId: string | null;
  details: unknown;

  constructor(
    status: number,
    code: string,
    message: string,
    requestId: string | null,
    details?: unknown,
  ) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.requestId = requestId;
    this.details = details;
  }
}

function newIdempotencyKey(): string {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) {
    return crypto.randomUUID();
  }
  return `key-${Date.now()}-${Math.random().toString(36).slice(2)}`;
}

export { newIdempotencyKey };

async function parseBody(res: Response): Promise<unknown> {
  const text = await res.text();
  if (!text) return null;
  try {
    return JSON.parse(text) as unknown;
  } catch {
    return text;
  }
}

function isErrorEnvelope(
  body: unknown,
): body is {
  error: {
    code?: string;
    message?: string;
    details?: unknown;
    request_id?: string;
  };
} {
  return (
    typeof body === "object" &&
    body !== null &&
    "error" in body &&
    body.error !== null &&
    !Array.isArray(body.error) &&
    typeof (body as { error: unknown }).error === "object"
  );
}

/** Core fetch: same-origin BFF call + CSRF header on mutations, maps the error envelope to ApiError. */
export async function apiFetch<T>(
  path: string,
  init: RequestInit = {},
): Promise<T> {
  const headers = new Headers(init.headers);
  const method = (init.method ?? "GET").toUpperCase();
  if (method !== "GET" && method !== "HEAD") {
    const csrf = getCsrfToken();
    if (csrf) headers.set("X-CSRF-Token", csrf);
  }
  if (init.body && !(init.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  const res = await fetch(`${BFF_BASE}${path}`, { ...init, headers });
  const body = await parseBody(res);
  if (!res.ok) {
    if (isErrorEnvelope(body)) {
      throw new ApiError(
        res.status,
        body.error.code ?? "UNKNOWN",
        body.error.message ?? `Request failed (${res.status})`,
        body.error.request_id ?? null,
        body.error.details,
      );
    }
    throw new ApiError(
      res.status,
      "UNKNOWN",
      `Request failed (${res.status})`,
      null,
    );
  }
  return body as T;
}

export function buildQuery(params: Record<string, string | undefined>): string {
  const search = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== "") search.set(key, value);
  }
  const query = search.toString();
  return query ? `?${query}` : "";
}

/* --- Auth (server routes — the browser never sees a token) ------- */

/** Sign-in result: either the user, or an MFA step to complete. */
export interface LoginResult {
  user?: Me;
  mfa_required?: boolean;
  enrolled?: boolean;
}

/** Sign in through the server login route (sets HttpOnly cookies). */
export async function login(email: string, password: string): Promise<LoginResult> {
  const res = await fetch("/api/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  const body = await parseBody(res);
  if (!res.ok) {
    if (isErrorEnvelope(body)) {
      throw new ApiError(
        res.status,
        body.error.code ?? "UNKNOWN",
        body.error.message ?? `Request failed (${res.status})`,
        body.error.request_id ?? null,
        body.error.details,
      );
    }
    throw new ApiError(res.status, "UNKNOWN", `Request failed (${res.status})`, null);
  }
  return body as LoginResult;
}

/** Sign out through the server logout route (revokes + clears cookies). */
export async function logout(): Promise<void> {
  const csrf = getCsrfToken();
  await fetch("/api/auth/logout", {
    method: "POST",
    headers: csrf ? { "X-CSRF-Token": csrf } : {},
  });
}

export async function getMe(): Promise<Me> {
  const res = await fetch("/api/auth/session");
  const body = await parseBody(res);
  if (!res.ok) {
    if (isErrorEnvelope(body)) {
      throw new ApiError(
        res.status,
        body.error.code ?? "UNKNOWN",
        body.error.message ?? `Request failed (${res.status})`,
        body.error.request_id ?? null,
        body.error.details,
      );
    }
    throw new ApiError(res.status, "UNKNOWN", `Request failed (${res.status})`, null);
  }
  return (body as { user: Me }).user;
}

/* --- Password reset + MFA (server routes, FR-18) ------------------ */

export async function requestPasswordReset(email: string): Promise<void> {
  const res = await fetch("/api/auth/reset-request", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email }),
  });
  if (!res.ok) {
    const body = await parseBody(res);
    if (isErrorEnvelope(body)) {
      throw new ApiError(res.status, body.error.code ?? "UNKNOWN", body.error.message ?? "Request failed.", body.error.request_id ?? null);
    }
    throw new ApiError(res.status, "UNKNOWN", "Request failed.", null);
  }
}

export async function confirmPasswordReset(
  accessToken: string,
  refreshToken: string,
  password: string,
): Promise<void> {
  const res = await fetch("/api/auth/reset-confirm", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ access_token: accessToken, refresh_token: refreshToken, password }),
  });
  if (!res.ok) {
    const body = await parseBody(res);
    if (isErrorEnvelope(body)) {
      throw new ApiError(res.status, body.error.code ?? "UNKNOWN", body.error.message ?? "Request failed.", body.error.request_id ?? null);
    }
    throw new ApiError(res.status, "UNKNOWN", "Request failed.", null);
  }
}

export interface MfaFactor {
  id: string;
  friendly_name: string | null;
  factor_type: string;
  status: string;
}

export async function getMfaStatus(): Promise<{ aal: string; next_aal: string; factors: MfaFactor[] }> {
  const res = await fetch("/api/auth/mfa/status");
  const body = await parseBody(res);
  if (!res.ok) {
    if (isErrorEnvelope(body)) {
      throw new ApiError(res.status, body.error.code ?? "UNKNOWN", body.error.message ?? "Request failed.", body.error.request_id ?? null);
    }
    throw new ApiError(res.status, "UNKNOWN", "Request failed.", null);
  }
  return body as { aal: string; next_aal: string; factors: MfaFactor[] };
}

export async function enrollMfa(): Promise<{ id: string; totp: { secret: string; uri: string } }> {
  const res = await fetch("/api/auth/mfa/enroll", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ friendly_name: "PayableFix" }),
  });
  const body = await parseBody(res);
  if (!res.ok) {
    if (isErrorEnvelope(body)) {
      throw new ApiError(res.status, body.error.code ?? "UNKNOWN", body.error.message ?? "Request failed.", body.error.request_id ?? null);
    }
    throw new ApiError(res.status, "UNKNOWN", "Request failed.", null);
  }
  return body as { id: string; totp: { secret: string; uri: string } };
}

export async function challengeMfa(factorId: string): Promise<{ challenge_id: string }> {
  const res = await fetch("/api/auth/mfa/challenge", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ factor_id: factorId }),
  });
  const body = await parseBody(res);
  if (!res.ok) {
    if (isErrorEnvelope(body)) {
      throw new ApiError(res.status, body.error.code ?? "UNKNOWN", body.error.message ?? "Request failed.", body.error.request_id ?? null);
    }
    throw new ApiError(res.status, "UNKNOWN", "Request failed.", null);
  }
  return body as { challenge_id: string };
}

export async function verifyMfa(factorId: string, challengeId: string, code: string): Promise<{ user: Me }> {
  const res = await fetch("/api/auth/mfa/verify", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ factor_id: factorId, challenge_id: challengeId, code }),
  });
  const body = await parseBody(res);
  if (!res.ok) {
    if (isErrorEnvelope(body)) {
      throw new ApiError(res.status, body.error.code ?? "UNKNOWN", body.error.message ?? "Request failed.", body.error.request_id ?? null);
    }
    throw new ApiError(res.status, "UNKNOWN", "Request failed.", null);
  }
  return body as { user: Me };
}

/* --- Invoices ------------------------------------------------------ */

export interface InvoiceFilters {
  status?: string;
  vendor_id?: string;
  reason_code?: string;
  date_from?: string;
  date_to?: string;
  q?: string;
  sort?: string;
  limit?: number;
  cursor?: string;
}

export async function listInvoices(
  filters: InvoiceFilters,
): Promise<Page<Invoice>> {
  return apiFetch<Page<Invoice>>(
    `/invoices${buildQuery({
      status: filters.status,
      vendor_id: filters.vendor_id,
      reason_code: filters.reason_code,
      date_from: filters.date_from,
      date_to: filters.date_to,
      q: filters.q,
      sort: filters.sort,
      limit: filters.limit ? String(filters.limit) : undefined,
      cursor: filters.cursor,
    })}`,
  );
}

export async function getInvoice(id: string): Promise<Invoice> {
  const invoice = await apiFetch<Invoice>(`/invoices/${encodeURIComponent(id)}`);
  const extraction = invoice.extraction;
  return {
    ...invoice,
    raw_text: extraction?.raw_text ?? invoice.raw_text,
    field_confidence: extraction?.field_confidence ?? invoice.field_confidence,
    field_bbox: extraction?.field_bbox ?? invoice.field_bbox,
  };
}

export function invoicePreviewUrl(id: string, field: string): string {
  return `${BFF_BASE}/invoices/${encodeURIComponent(id)}/preview?field=${encodeURIComponent(field)}`;
}

export async function uploadInvoice(file: File): Promise<Invoice> {
  const form = new FormData();
  form.append("file", file);
  const created = await apiFetch<Invoice>("/invoices", { method: "POST", body: form });
  if (typeof created?.id !== "string" || !created.id.trim()) {
    throw new ApiError(502, "UPLOAD_UNCONFIRMED", "Upload could not be confirmed. Check the invoice list before retrying.", null);
  }
  return created;
}

export async function patchInvoiceFields(
  id: string,
  fields: Record<string, unknown>,
): Promise<Invoice> {
  return apiFetch<Invoice>(`/invoices/${encodeURIComponent(id)}/fields`, {
    method: "PATCH",
    body: JSON.stringify(fields),
  });
}

export async function rematchInvoice(id: string): Promise<Invoice> {
  return apiFetch<Invoice>(`/invoices/${encodeURIComponent(id)}/rematch`, {
    method: "POST",
  });
}

export async function postInvoiceToErp(
  id: string,
  idempotencyKey: string,
): Promise<{ invoice_id: string; erp_reference?: string; status?: string }> {
  return apiFetch(`/invoices/${encodeURIComponent(id)}/post`, {
    method: "POST",
    headers: { "Idempotency-Key": idempotencyKey },
    body: JSON.stringify({}),
  });
}

/** Link a credit note to its original invoice (FR-07). The link is
 *  immutable once set; the server validates amount, vendor,
 *  currency and the original's status. */
export async function linkCreditNoteOriginal(
  id: string,
  originalInvoiceId: string,
): Promise<Invoice> {
  return apiFetch<Invoice>(
    `/invoices/${encodeURIComponent(id)}/link-original`,
    {
      method: "POST",
      body: JSON.stringify({ original_invoice_id: originalInvoiceId }),
    },
  );
}

/** Mark an invoice disputed (FR-08): posting and decisions block
 *  while the dispute stands. */
export async function disputeInvoice(id: string): Promise<Invoice> {
  return apiFetch<Invoice>(`/invoices/${encodeURIComponent(id)}/dispute`, {
    method: "POST",
  });
}

/** Void an invoice (FR-08): terminal, releases reserved quantities.
 *  A posted invoice cannot be voided here. */
export async function voidInvoice(id: string): Promise<Invoice> {
  return apiFetch<Invoice>(`/invoices/${encodeURIComponent(id)}/void`, {
    method: "POST",
  });
}

/** URL of the stored original file for an invoice (GET /invoices/{id}/file).
 *  Same-origin BFF download: the browser navigates to it and the
 *  proxy attaches the session's Bearer token server-side, so no
 *  token ever appears in a URL. The server 404s when no file was stored. */
export function downloadInvoiceFileUrl(id: string): string {
  return `${BFF_BASE}/invoices/${encodeURIComponent(id)}/file`;
}

export function exportInvoicesCsvUrl(filters: InvoiceFilters): string {
  return `${BFF_BASE}/invoices/export${buildQuery({
    format: "csv",
    status: filters.status,
    vendor_id: filters.vendor_id,
    reason_code: filters.reason_code,
    date_from: filters.date_from,
    date_to: filters.date_to,
    q: filters.q,
  })}`;
}

/* --- Exceptions ---------------------------------------------------- */

export interface ExceptionFilters {
  q?: string;
  status?: string;
  reason_code?: string;
  limit?: number;
  cursor?: string;
}

export async function listExceptions(
  filters: ExceptionFilters,
): Promise<Page<ApiException>> {
  return apiFetch<Page<ApiException>>(
    `/exceptions${buildQuery({
      q: filters.q,
      status: filters.status,
      reason_code: filters.reason_code,
      limit: filters.limit ? String(filters.limit) : undefined,
      cursor: filters.cursor,
    })}`,
  );
}

export async function getException(id: string): Promise<ApiException> {
  return apiFetch<ApiException>(`/exceptions/${encodeURIComponent(id)}`);
}

export async function decideException(
  id: string,
  decision: "approve" | "reject",
  reason: string,
  idempotencyKey: string,
): Promise<{ exception_id: string; status: string; audit_event_id?: number }> {
  return apiFetch(`/exceptions/${encodeURIComponent(id)}/decision`, {
    method: "POST",
    headers: { "Idempotency-Key": idempotencyKey },
    body: JSON.stringify({ decision, reason }),
  });
}

/* --- Master data --------------------------------------------------- */

export async function listVendors(): Promise<Page<Vendor>> {
  return apiFetch<Page<Vendor>>("/vendors?limit=100");
}

export async function listPurchaseOrders(): Promise<Page<PurchaseOrder>> {
  return apiFetch<Page<PurchaseOrder>>("/purchase-orders?limit=100");
}

export async function listGoodsReceipts(): Promise<Page<GoodsReceipt>> {
  return apiFetch<Page<GoodsReceipt>>("/goods-receipts?limit=100");
}

export async function listContracts(): Promise<Page<Contract>> {
  return apiFetch<Page<Contract>>("/contracts?limit=100");
}

/* --- Audit, metrics, settings -------------------------------------- */

export async function listAudit(
  limit = 100,
  cursor?: string,
): Promise<Page<AuditEvent>> {
  return apiFetch<Page<AuditEvent>>(
    `/audit${buildQuery({ limit: String(limit), cursor })}`,
  );
}

export async function verifyAuditChain(): Promise<{
  intact: boolean;
  first_broken_id: number | null;
  checked: number;
}> {
  return apiFetch("/audit/verify", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function getMetrics(): Promise<MetricsSummary> {
  return apiFetch<MetricsSummary>("/metrics/summary");
}

export async function getSettings(): Promise<Settings> {
  return apiFetch<Settings>("/settings");
}

export async function updateSettings(settings: Settings): Promise<Settings> {
  return apiFetch<Settings>("/settings", {
    method: "PUT",
    body: JSON.stringify(settings),
  });
}

/** Human-readable money: amounts arrive as Decimal strings; format them
 *  with tabular numerals and the currency code, never via floats.
 *  Decimal strings are formatted digit-by-digit (exact to the cent,
 *  rounded half-up at 2dp): routing them through Number() silently
 *  loses cents once the amount passes float precision (~2^53). */
function addOneToDigitString(digits: string): string {
  const chars = digits.split("");
  let i = chars.length - 1;
  while (i >= 0 && chars[i] === "9") {
    chars[i] = "0";
    i -= 1;
  }
  if (i < 0) return `1${chars.join("")}`;
  chars[i] = String(Number(chars[i]) + 1);
  return chars.join("");
}

function formatDecimalString(amount: string): string | null {
  const match = /^(-?)(\d+)(?:\.(\d+))?$/.exec(amount.trim());
  if (!match) return null;
  const sign = match[1] ?? "";
  let whole = match[2] ?? "0";
  const fracRaw = match[3] ?? "";
  let cents = Number((fracRaw + "00").slice(0, 2));
  if (fracRaw.length > 2 && fracRaw[2] >= "5") {
    cents += 1;
    if (cents === 100) {
      cents = 0;
      whole = addOneToDigitString(whole);
    }
  }
  const grouped = whole.replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  // A sub-cent negative rounds to zero, not to negative zero:
  // "-0.00" reads as a negative amount of nothing.
  const isZero = /^0*$/.test(whole) && cents === 0;
  return `${isZero ? "" : sign}${grouped}.${String(cents).padStart(2, "0")}`;
}

export function formatMoney(
  amount: string | number | null | undefined,
  currency?: string | null,
): string {
  if (amount === null || amount === undefined || amount === "") return "—";
  if (typeof amount === "string") {
    const exact = formatDecimalString(amount);
    if (exact !== null) return currency ? `${currency} ${exact}` : exact;
    // Non-plain-decimal strings (e.g. scientific notation) fall back
    // to the numeric path below rather than rendering raw.
  }
  const numeric = Number(amount);
  if (Number.isNaN(numeric)) return String(amount);
  // en-US grouping (1,462,500.00): consistent 3-digit groups for finance
  // figures, rather than the lakh/crore grouping of en-PK.
  const formatted = new Intl.NumberFormat("en-US", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(numeric);
  // Same negative-zero rule as the string path above.
  if (formatted === "-0.00") return currency ? `${currency} 0.00` : "0.00";
  return currency ? `${currency} ${formatted}` : formatted;
}
