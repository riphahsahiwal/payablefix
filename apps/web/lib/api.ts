/**
 * Typed fetch client for the AP Invoice API.
 *
 * Auth token: stored in a `SameSite=Lax` cookie named `ap_token`.
 * DEMO-ONLY: this is not an HttpOnly cookie, so JavaScript can read it.
 * Supabase Auth (Phase 3) is wired through this same cookie on purpose:
 * `lib/supabase` mirrors the Supabase session's access token here, so
 * the Bearer flow is identical in stub and Supabase mode. The planned
 * hardening is Supabase SSR (HttpOnly) cookies — a separate change,
 * not done here (see docs/implementation-contract.md §6).
 * Never store the token in localStorage.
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

export const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
const API_V1 = `${API_BASE}/api/v1`;

export const TOKEN_COOKIE = "ap_token";

export function getToken(): string | null {
  if (typeof document === "undefined") return null;
  const match = document.cookie
    .split(";")
    .map((c) => c.trim())
    .find((c) => c.startsWith(`${TOKEN_COOKIE}=`));
  return match
    ? decodeURIComponent(match.slice(TOKEN_COOKIE.length + 1))
    : null;
}

export function setToken(token: string): void {
  // SameSite=Lax, path-wide; expires with the browser session.
  // Secure on HTTPS only: a Secure cookie set over plain HTTP is
  // refused by the browser, which would break local dev / E2E.
  document.cookie = `${TOKEN_COOKIE}=${encodeURIComponent(token)}; path=/; SameSite=Lax${cookieSecureSuffix()}`;
}

export function clearToken(): void {
  // The deletion must carry the same attributes as the cookie
  // itself, including Secure on HTTPS — otherwise the browser
  // keeps the Secure cookie and the user stays signed in.
  document.cookie = `${TOKEN_COOKIE}=; path=/; SameSite=Lax; Max-Age=0${cookieSecureSuffix()}`;
}

/** "; Secure" when this page was served over HTTPS, "" otherwise. */
export function cookieSecureSuffix(): string {
  if (typeof window === "undefined") return "";
  return window.location.protocol === "https:" ? "; Secure" : "";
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
    typeof (body as { error: unknown }).error === "object"
  );
}

/** Core fetch: adds Bearer auth, maps the error envelope to ApiError. */
export async function apiFetch<T>(
  path: string,
  init: RequestInit = {},
): Promise<T> {
  const headers = new Headers(init.headers);
  const token = getToken();
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (
    init.body &&
    !(init.body instanceof FormData) &&
    !headers.has("Content-Type")
  ) {
    headers.set("Content-Type", "application/json");
  }
  const res = await fetch(`${API_V1}${path}`, { ...init, headers });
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

/* --- Auth ---------------------------------------------------------- */

export async function login(
  email: string,
  password: string,
): Promise<{ access_token: string }> {
  return apiFetch<{ access_token: string }>("/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export async function getMe(): Promise<Me> {
  return apiFetch<Me>("/auth/me");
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
  return apiFetch<Invoice>(`/invoices/${encodeURIComponent(id)}`);
}

export async function uploadInvoice(file: File): Promise<Invoice> {
  const form = new FormData();
  form.append("file", file);
  return apiFetch<Invoice>("/invoices", { method: "POST", body: form });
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
 *  Fetched with the Bearer token (same blob-download pattern as the
 *  CSV export); the server 404s when no file was stored. */
export function downloadInvoiceFileUrl(id: string): string {
  return `${API_V1}/invoices/${encodeURIComponent(id)}/file`;
}

export function exportInvoicesCsvUrl(filters: InvoiceFilters): string {
  return `${API_V1}/invoices/export${buildQuery({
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
