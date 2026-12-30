/** Shared API types, derived from API.md §4–§5 and
 *  docs/implementation-contract.md §5. Fields the backend may omit are
 *  optional so the UI degrades instead of crashing while the API lands. */

export type InvoiceStatus =
  | "uploaded"
  | "extracting"
  | "matched"
  | "exception"
  | "approved"
  | "rejected"
  | "posted"
  | "failed"
  | "disputed"
  | "voided";

export type ExceptionStatus = "open" | "approved" | "rejected";

export interface LatestPosting {
  status?: string;
  idempotency_key?: string;
  attempts?: number;
  transient?: boolean;
  error?: string;
}

export interface InvoiceLine {
  line_no: number;
  sku?: string | null;
  description?: string | null;
  qty?: string | null;
  unit_price?: string | null;
  amount?: string | null;
  tax_rate?: string | null;
  field_confidence?: Record<string, number>;
}

export interface MatchInfo {
  outcome?: string;
  engine_version?: string;
  rules_version?: string;
  findings?: Finding[];
  /** Full stored match result (match_results.details): carries
   *  po_number_repaired (FR-33) and every finding's evidence. */
  details?: Record<string, unknown>;
}

export interface Finding {
  reason_code: string;
  severity: "low" | "medium" | "high";
  variance_amount?: string | null;
  evidence?: Record<string, unknown>;
}

export interface Invoice {
  exceptions?: ApiException[];
  id: string;
  status: InvoiceStatus | string;
  vendor?: { id?: string; name?: string } | null;
  vendor_id?: string | null;
  invoice_number?: string | null;
  invoice_date?: string | null;
  po_number?: string | null;
  currency?: string | null;
  subtotal?: string | null;
  tax_total?: string | null;
  total?: string | null;
  lines?: InvoiceLine[];
  match?: MatchInfo | null;
  extraction?: {
    method: string;
    raw_text?: string;
    field_confidence?: Invoice["field_confidence"];
    field_bbox?: Invoice["field_bbox"];
  } | null;
  field_confidence?: Record<string, number>;
  field_bbox?: Record<
    string,
    { page: number; x0: number; y0: number; x1: number; y1: number }
  >;
  raw_text?: string | null;
  file_sha256?: string | null;
  /** Storage path of the original file, when one was uploaded.
   *  Null for seeded invoices (no file stored). Drives the
   *  "Download original" action on the detail page. */
  storage_path?: string | null;
  /** Auth user id of the uploader (the API selects it on invoice
   *  detail). Drives the segregation-of-duties UI. */
  uploaded_by?: string | null;
  duplicate_of?: string | null;
  /** FR-07: 'invoice' or 'credit_note'; the original this credit
   *  note credits, when linked. */
  document_type?: string | null;
  original_invoice_id?: string | null;
  /** FR-30: latest ERP posting row (status + stored idempotency key),
   *  so a failed transient post can be retried with the same key. */
  latest_posting?: LatestPosting | null;
  created_at?: string | null;
  updated_at?: string | null;
}

export interface ApiException {
  id: string;
  invoice_id?: string | null;
  invoice_number?: string | null;
  reason_code: string;
  severity: "low" | "medium" | "high";
  variance_amount?: string | null;
  /** Currency of the invoice this exception belongs to (the API joins
   *  it in). Drives PKR-consistent variance formatting. */
  invoice_currency?: string | null;
  /** Total of the invoice this exception belongs to (the API joins
   *  it in). The approval limit is checked against this total, so
   *  the decision confirmation shows it as the amount. */
  invoice_total?: string | null;
  /** Auth user id of the invoice uploader (the API joins it in on
   *  getException). Drives the segregation-of-duties UI. */
  uploaded_by?: string | null;
  evidence?: Record<string, unknown>;
  agent_explanation?: string | null;
  explanation_source?: string | null;
  proposed_action?: string | null;
  status: ExceptionStatus | string;
  created_at?: string | null;
}

export interface Vendor {
  id: string;
  name: string;
  tax_id?: string | null;
  currency?: string | null;
}

export interface PurchaseOrder {
  id: string;
  po_number: string;
  vendor_id?: string | null;
  vendor_name?: string | null;
  currency?: string | null;
  status?: string | null;
  total?: string | null;
  lines?: Array<{
    line_no: number;
    sku?: string | null;
    qty?: string | null;
    unit_price?: string | null;
  }>;
}

export interface GoodsReceipt {
  id: string;
  grn_number?: string | null;
  po_number?: string | null;
  po_id?: string | null;
  received_date?: string | null;
  lines?: Array<{
    po_line_id?: string | null;
    sku?: string | null;
    qty_received?: string | null;
  }>;
}

export interface Contract {
  id: string;
  contract_no?: string;
  vendor_id?: string | null;
  vendor_name?: string | null;
  valid_from?: string | null;
  valid_to?: string | null;
  prices?: Array<{
    sku?: string | null;
    agreed_unit_price?: string | null;
    clause_ref?: string | null;
  }>;
}

export interface AuditEvent {
  occurred_at?: string | null;
  id: number;
  event_type: string;
  actor?: string | null;
  actor_id?: string | null;
  entity_type?: string | null;
  entity_id?: string | null;
  payload?: Record<string, unknown>;
  hash?: string | null;
  prev_hash?: string | null;
  created_at?: string | null;
}

export interface MetricsSummary {
  counts_by_status?: Record<string, number>;
  total_invoices?: number;
  exception_rate?: number;
  open_by_reason?: Record<string, number>;
  open_exceptions?: number;
  flagged_savings?: string | number | null;
}

export interface Settings {
  price_tolerance_pct?: string | number | null;
  qty_tolerance_pct?: string | number | null;
  amount_tolerance?: string | number | null;
  confidence_threshold?: string | number | null;
}

export interface Page<T> {
  items: T[];
  next_cursor: string | null;
}

export interface Membership {
  tenant_id: string;
  role: string;
  approval_limit?: string | number | null;
  /** Task 7 (evaluation): trial flags, exactly as GET /auth/me
   *  returns them. The server enforces expiry; the UI only displays. */
  is_trial?: boolean;
  trial_expires_at?: string | null;
}

/** Current user, exactly as GET /auth/me returns it: the role lives
 *  inside `memberships`, one entry per tenant — there is no top-level
 *  `role` field. See lib/membership.ts for how the displayed role is
 *  derived from this. */
export interface Me {
  financial_action_hold?: boolean;
  id: string;
  email: string;
  memberships: Membership[];
}
