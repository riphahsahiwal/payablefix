"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useState, useRef, useEffect, type FormEvent } from "react";

import {
  ApiError,
  disputeInvoice,
  downloadInvoiceFileUrl,
  formatMoney,
  getInvoice,
  invoicePreviewUrl,
  linkCreditNoteOriginal,
  listExceptions,
  listVendors,
  newIdempotencyKey,
  patchInvoiceFields,
  postInvoiceToErp,
  rematchInvoice,
  voidInvoice,
} from "../../../../lib/api";
import { activeMembership } from "../../../../lib/membership";
import { canDecide } from "../../../../lib/sod";
import { useAuth } from "../../../../lib/auth";
import { formatDate } from "../../../../lib/dates";
import type { Invoice } from "../../../../lib/types";
import { reasonLabel } from "../../../../lib/reasons";
import { comparisonText, formatVariance } from "../../../../lib/variance";
import { ConfidenceChip } from "../../../../components/ConfidenceChip";
import { EmptyState } from "../../../../components/EmptyState";
import { LoadingSkeleton } from "../../../../components/LoadingSkeleton";
import { PageHeader } from "../../../../components/PageHeader";
import { SeverityBadge } from "../../../../components/SeverityBadge";
import { StatusBadge } from "../../../../components/StatusBadge";
import { useToast } from "../../../../components/Toast";

/** The four legs of the deterministic match (PRD, matching.py).
 *  When the match reports no findings, every leg passed — the
 *  detail page shows the four legs as passed rather than a single
 *  sentence, so a reviewer can see what was checked. */
const MATCH_LEGS = ["PO", "GRN", "Contract price", "Tax & totals"];

type Source = { field: string; label: string; page: number };

function DocumentPreview({
  id,
  source,
  close,
}: {
  id: string;
  source: Source;
  close: () => void;
}) {
  const panel = useRef<HTMLDivElement>(null);
  useEffect(() => {
    panel.current?.focus();
  }, []);
  const [zoom, setZoom] = useState(100);
  const [failed, setFailed] = useState(false);
  return (
    <div className="invoice-preview" role="region" aria-label="Document preview" ref={panel}
      tabIndex={-1} onKeyDown={(e) => { if (e.key === "Escape") close(); }}>
      <div className="preview-controls">
        <strong aria-live="polite">
          {source.label} · Page {source.page}
        </strong>
        <button
          type="button"
          disabled={failed || zoom <= 75}
          aria-label="Zoom out"
          onClick={() => setZoom((z) => z - 25)}
        >
          −
        </button>
        <span>{zoom}%</span>
        <button
          type="button"
          disabled={failed || zoom >= 250}
          aria-label="Zoom in"
          onClick={() => setZoom((z) => z + 25)}
        >
          +
        </button>
        <button type="button" onClick={close}>
          Close preview
        </button>
      </div>
      {failed ? (
        <p role="alert">
          Preview unavailable. Review the text below or download the original.
        </p>
      ) : (
        <div
          role="region"
          aria-label="Invoice preview"
          className="preview-scroll"
          tabIndex={0}
        >
          {/* The authenticated BFF must receive the browser session directly. */}
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src={invoicePreviewUrl(id, source.field)}
            onError={() => setFailed(true)}
            alt={`${source.label} highlighted on page ${source.page}`}
            style={{ width: `${zoom}%`, maxWidth: "none" }}
          />
        </div>
      )}
    </div>
  );
}

function FieldRow({
  label,
  value,
  confidence,
  bbox,
  field,
  show,
}: {
  field: string;
  show: (source: Source, trigger: HTMLButtonElement) => void;
  label: string;
  value: string;
  confidence?: number;
  bbox?: { page: number; x0: number; y0: number; x1: number; y1: number };
}) {
  return (
    <tr>
      <th scope="row">{label}</th>
      <td className="amount">{value}</td>
      <td>
        {/* A confidence chip only when the extractor scored the field:
         * a "no score" chip on every row is noise, not information. */}
        {confidence !== undefined && confidence !== null ? (
          <ConfidenceChip value={confidence} />
        ) : (
          <span className="muted">—</span>
        )}
        {bbox ? (
          <button
            type="button"
            className="source-link"
            onClick={(event) => show({ label, field, page: bbox.page + 1 }, event.currentTarget)}
            aria-label={`Show ${label} on page ${bbox.page + 1}`}
          >
            Show {label} on page {bbox.page + 1}
          </button>
        ) : null}
      </td>
    </tr>
  );
}

export default function InvoiceDetailPage() {
  const params = useParams();
  const { user } = useAuth();
  const membership = activeMembership(user);
  const held = user?.financial_action_hold || membership?.is_trial;
  const approver = canDecide(membership?.role) && !membership?.is_trial;
  const editable = approver || (membership?.role === "ap_clerk" && !membership.is_trial);
  const id = String(params.id);
  const queryClient = useQueryClient();
  const { showToast } = useToast();
  const [showForm, setShowForm] = useState(false);
  const [postResult, setPostResult] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [downloading, setDownloading] = useState(false);
  const [originalId, setOriginalId] = useState("");
  const [selection, setSelection] = useState<(Source & { id: string }) | null>(
    null,
  );
  const sourceTrigger = useRef<HTMLButtonElement | null>(null);
  function showSource(source: Source, trigger: HTMLButtonElement) {
    sourceTrigger.current = trigger;
    setSelection({ ...source, id });
  }
  function closePreview() {
    setSelection(null);
    sourceTrigger.current?.focus();
    sourceTrigger.current = null;
  }

  async function handleDownloadOriginal() {
    setActionError(null);
    setDownloading(true);
    try {
      // Same-origin BFF download: the proxy attaches the session's
      // Bearer token server-side, so no token is needed here.
      const res = await fetch(downloadInvoiceFileUrl(id));
      if (!res.ok) throw new Error(`Download failed (${res.status})`);
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = `${invoice?.invoice_number ?? id}.pdf`;
      anchor.click();
      URL.revokeObjectURL(url);
    } catch {
      setActionError("The original file is not available for this invoice.");
    } finally {
      setDownloading(false);
    }
  }

  const {
    data: invoice,
    isPending,
    isError,
    error,
  } = useQuery({
    queryKey: ["invoice", id],
    queryFn: () => getInvoice(id),
    // API.md §9: poll every 2 s while extracting.
    refetchInterval: (query) =>
      query.state.data?.status === "extracting" ||
      query.state.data?.status === "uploaded"
        ? 2000
        : false,
  });

  // Older responses may omit the nested list. Never infer a clear invoice
  // from an incomplete or failed queue request.
  const { data: exceptionsData, isPending: exceptionsPending, isError: exceptionsFailed } = useQuery({
    queryKey: ["exceptions", "invoice", id],
    queryFn: () => listExceptions({ limit: 100 }),
    enabled: !!invoice && !Array.isArray(invoice.exceptions),
  });
  const exceptions = invoice?.exceptions ?? (exceptionsData?.items ?? []).filter(
    (e) => e.invoice_id === id,
  );

  const rematch = useMutation({
    mutationFn: () => rematchInvoice(id),
    onSuccess: (updated) => {
      queryClient.setQueryData(["invoice", id], updated);
      // A re-match can create exceptions; the list below is a separate
      // query and must refresh too, or it keeps showing "No exceptions".
      void queryClient.invalidateQueries({
        queryKey: ["exceptions", "invoice", id],
      });
      showToast("Match re-run.");
    },
    onError: (err) => {
      setActionError(
        err instanceof ApiError ? err.message : "Re-match failed.",
      );
    },
  });

  const postToErp = useMutation({
    // FR-30: a retry passes the STORED key (same-key retry for a
    // transient failure); a fresh post mints a new one.
    mutationFn: (storedKey?: string) =>
      postInvoiceToErp(id, storedKey ?? newIdempotencyKey()),
    onSuccess: (result) => {
      setPostResult(
        `Draft posted to ERP${result.erp_reference ? ` (${result.erp_reference})` : ""}.`,
      );
      showToast("Draft posted to ERP.");
      void queryClient.invalidateQueries({ queryKey: ["invoice", id] });
    },
    onError: (err) => {
      setActionError(
        err instanceof ApiError ? err.message : "ERP posting failed.",
      );
    },
  });

  const linkOriginal = useMutation({
    mutationFn: (originalId: string) => linkCreditNoteOriginal(id, originalId),
    onSuccess: (updated) => {
      queryClient.setQueryData(["invoice", id], updated);
      showToast("Credit note linked to its original invoice.");
    },
    onError: (err) => {
      setActionError(
        err instanceof ApiError
          ? err.message
          : "Linking the credit note failed.",
      );
    },
  });

  const dispute = useMutation({
    mutationFn: () => disputeInvoice(id),
    onSuccess: (updated) => {
      queryClient.setQueryData(["invoice", id], updated);
      showToast("Invoice marked disputed. Posting and decisions are blocked.");
    },
    onError: (err) => {
      setActionError(
        err instanceof ApiError ? err.message : "Marking disputed failed.",
      );
    },
  });

  const voidIt = useMutation({
    mutationFn: () => voidInvoice(id),
    onSuccess: (updated) => {
      queryClient.setQueryData(["invoice", id], updated);
      showToast("Invoice voided. Reserved quantities are released.");
    },
    onError: (err) => {
      setActionError(
        err instanceof ApiError ? err.message : "Voiding the invoice failed.",
      );
    },
  });

  if (isPending) {
    return (
      <div>
        <PageHeader title="Invoice" />
        <LoadingSkeleton />
      </div>
    );
  }
  if (isError || !invoice) {
    return (
      <div>
        <PageHeader title="Invoice" />
        <div className="error-box" role="alert">
          Invoice could not be loaded.
          {error instanceof ApiError && error.requestId
            ? ` Request ${error.requestId}.`
            : ""}
        </div>
      </div>
    );
  }

  const conf = invoice.field_confidence ?? {};
  const findings = invoice.match?.findings ?? [];
  // FR-33: verbatim vs repaired PO number, auditable at a glance.
  const repairedEvidence = findings.find(
    (f) =>
      (f.evidence as Record<string, unknown> | undefined)
        ?.po_number_repaired === true,
  )?.evidence as Record<string, unknown> | undefined;
  const poRepaired =
    (invoice.match?.details?.po_number_repaired as boolean | undefined) ??
    repairedEvidence?.po_number_repaired === true;
  const poRaw =
    (invoice.match?.details?.po_number_raw as string | undefined) ??
    (repairedEvidence?.po_number_raw as string | undefined);

  return (
    <div aria-live="polite">
      <p>
        <Link href="/invoices">← Invoices</Link>
      </p>
      <PageHeader
        title={
          <>
            Invoice {invoice.invoice_number ?? invoice.id}{" "}
            <StatusBadge status={invoice.status} />
          </>
        }
        subtitle={`${invoice.vendor?.name ?? "Unknown vendor"} · ${invoice.invoice_date ? formatDate(invoice.invoice_date) : "—"} · ${formatMoney(invoice.total, invoice.currency)}`}
        actions={
          <>
            {invoice.storage_path ? (
              <button
                type="button"
                className="button button-secondary"
                disabled={downloading}
                onClick={handleDownloadOriginal}
              >
                {downloading ? "Downloading…" : "Download original"}
              </button>
            ) : null}
            {editable && <><button
              type="button"
              className="button button-secondary"
              onClick={() => setShowForm((v) => !v)}
            >
              {showForm ? "Hide correction form" : "Correct fields"}
            </button>
            <button
              type="button"
              className="button button-secondary"
              disabled={rematch.isPending}
              onClick={() => rematch.mutate()}
            >
              Re-run match
            </button></>}
            {invoice.status === "approved" && held ? (
              <span className="banner" role="status">ERP posting is on hold, including retries.</span>
            ) : null}
            {approver && invoice.status === "approved" && !held ? (
              <button
                type="button"
                className="button"
                disabled={postToErp.isPending}
                onClick={() => postToErp.mutate()}
              >
                Post draft to ERP
              </button>
            ) : null}
            {approver && invoice.status === "approved" && !held &&
            invoice.latest_posting?.status === "failed" &&
            invoice.latest_posting.transient === true &&
            invoice.latest_posting.idempotency_key ? (
              <button
                type="button"
                className="button button-secondary"
                disabled={postToErp.isPending}
                onClick={() =>
                  postToErp.mutate(invoice.latest_posting?.idempotency_key)
                }
                title="Retries with the stored idempotency key — the ERP adapter replays or re-attempts the same posting, never a second one."
              >
                Retry posting (same key)
              </button>
            ) : null}
            {approver && [
              "uploaded",
              "extracting",
              "extracted",
              "matched",
              "cleared",
              "exception",
              "approved",
            ].includes(invoice.status) ? (
              <button
                type="button"
                className="button button-secondary"
                disabled={dispute.isPending}
                onClick={() => {
                  if (window.confirm(`Mark invoice ${invoice.invoice_number ?? id} as disputed? This blocks approval and posting.`)) dispute.mutate();
                }}
                title="Disputed invoices cannot be posted or decided until the dispute is resolved."
              >
                Mark disputed
              </button>
            ) : null}
            {approver && [
              "uploaded",
              "extracting",
              "extracted",
              "matched",
              "cleared",
              "exception",
              "approved",
              "disputed",
            ].includes(invoice.status) ? (
              <button
                type="button"
                className="button button-secondary"
                disabled={voidIt.isPending}
                onClick={() => {
                  if (window.confirm(`Void invoice ${invoice.invoice_number ?? id}? This releases reserved quantities and cannot be undone.`)) voidIt.mutate();
                }}
                title="Voiding is terminal and releases the reserved quantities."
              >
                Void invoice
              </button>
            ) : null}
          </>
        }
      />
      {invoice.status === "extracting" || invoice.status === "uploaded" ? (
        <p role="status">
          Extraction in progress — this page refreshes automatically.
        </p>
      ) : null}
      {invoice.status === "failed" ? (
        <div className="banner" role="alert">
          Extraction failed for this file. If the print is faint, rescan the
          original at 200 DPI or higher or ask for a PDF with selectable text.
          Check each digit and decimal point against the source before you enter
          the invoice manually with Correct fields below.
        </div>
      ) : null}
      {!["uploaded", "extracting", "failed"].includes(invoice.status) &&
      !invoice.raw_text &&
      (invoice.lines ?? []).length === 0 ? (
        <div className="banner" role="status">
          No text could be read from this file. Enter the invoice manually with
          Correct fields below.
        </div>
      ) : null}
      {actionError ? (
        <div className="error-box" role="alert">
          {actionError}
        </div>
      ) : null}
      {postResult ? (
        <p role="status" className="card">
          {postResult}
        </p>
      ) : null}
      {invoice.document_type === "credit_note" ? (
        <div className="banner" role="status">
          Credit note — approved in two steps (approver, then admin) and never
          auto-clears.
          {invoice.original_invoice_id ? (
            <>
              {" "}
              Credits{" "}
              <Link href={`/invoices/${invoice.original_invoice_id}`}>
                the original invoice
              </Link>
              .
            </>
          ) : (
            " Link it to its original invoice before it can be approved."
          )}
        </div>
      ) : null}
      {editable && !invoice.original_invoice_id &&
      invoice.document_type === "credit_note" ? (
        <form
          className="card"
          aria-label="Link credit note to original invoice"
          onSubmit={(e: FormEvent) => {
            e.preventDefault();
            if (originalId.trim()) linkOriginal.mutate(originalId.trim());
          }}
        >
          <label htmlFor="original-invoice-id">
            Original invoice ID
            <input
              id="original-invoice-id"
              value={originalId}
              onChange={(e) => setOriginalId(e.target.value)}
              placeholder="UUID of the approved original invoice"
              style={{ display: "block", marginTop: 4, width: "100%" }}
            />
          </label>
          <p className="muted">
            The credit must be PKR, no larger than the original total, from the
            same vendor, and the original must be approved or posted. The link
            cannot be changed once set.
          </p>
          <button
            type="submit"
            className="button"
            disabled={linkOriginal.isPending || !originalId.trim()}
          >
            Link to original invoice
          </button>
        </form>
      ) : null}
      {invoice.status === "disputed" ? (
        <div className="banner" role="status">
          Disputed — posting and decisions are blocked while the dispute stands.
        </div>
      ) : null}
      {invoice.status === "voided" ? (
        <div className="banner" role="status">
          Voided — terminal. Reserved quantities have been released.
        </div>
      ) : null}

      <div className="split">
        <section
          className="card"
          aria-label="Document"
          id="invoice-source"
          tabIndex={-1}
        >
          <h2>Document</h2>
          {selection?.id === id && (
            <DocumentPreview
              key={selection.field}
              id={id}
              source={selection}
              close={closePreview}
            />
          )}
          {invoice.raw_text ? (
            <div className="doc-panel" role="region" aria-label="Extracted invoice text" tabIndex={0}>{invoice.raw_text}</div>
          ) : (
            <p className="muted">
              No extracted text available for this invoice.
              {invoice.storage_path
                ? " Use Download original above for the stored file."
                : " No original file was stored for this invoice."}
            </p>
          )}
          {invoice.file_sha256 ? (
            <p>
              <small className="muted">
                SHA-256: <span className="mono">{invoice.file_sha256}</span>
              </small>
            </p>
          ) : null}
          {invoice.duplicate_of ? (
            <p role="alert">
              Duplicate of{" "}
              <Link href={`/invoices/${invoice.duplicate_of}`}>
                the original invoice
              </Link>
              .
            </p>
          ) : null}
        </section>

        <section className="card" aria-label="Extracted fields">
          <h2>Extracted fields</h2>
          <div className="table-wrap" tabIndex={0} role="region" aria-label="Extracted values">
            <table>
              <thead>
                <tr>
                  <th scope="col">Field</th>
                  <th scope="col">Value</th>
                  <th scope="col">Confidence</th>
                </tr>
              </thead>
              <tbody>
                <FieldRow
                  label="Vendor"
                  value={invoice.vendor?.name ?? "Not identified"}
                  confidence={conf.vendor_name}
                  bbox={invoice.field_bbox?.vendor_name}
                  field="vendor_name"
                  show={showSource}
                />
                <FieldRow
                  label="Invoice number"
                  value={invoice.invoice_number ?? "—"}
                  confidence={conf.invoice_number}
                  bbox={invoice.field_bbox?.invoice_number}
                  field="invoice_number"
                  show={showSource}
                />
                <FieldRow
                  label="Invoice date"
                  value={
                    invoice.invoice_date
                      ? formatDate(invoice.invoice_date)
                      : "—"
                  }
                  confidence={conf.invoice_date}
                  bbox={invoice.field_bbox?.invoice_date}
                  field="invoice_date"
                  show={showSource}
                />
                <FieldRow
                  label="PO number"
                  value={invoice.po_number ?? "—"}
                  confidence={conf.po_number}
                  bbox={invoice.field_bbox?.po_number}
                  field="po_number"
                  show={showSource}
                />
                <FieldRow
                  label="Currency"
                  value={invoice.currency ?? "—"}
                  confidence={conf.currency}
                  bbox={invoice.field_bbox?.currency}
                  field="currency"
                  show={showSource}
                />
                <FieldRow
                  label="Subtotal"
                  value={formatMoney(invoice.subtotal, invoice.currency)}
                  confidence={conf.subtotal}
                  bbox={invoice.field_bbox?.subtotal}
                  field="subtotal"
                  show={showSource}
                />
                <FieldRow
                  label="Tax total"
                  value={formatMoney(invoice.tax_total, invoice.currency)}
                  confidence={conf.tax_total}
                  bbox={invoice.field_bbox?.tax_total}
                  field="tax_total"
                  show={showSource}
                />
                <FieldRow
                  label="Total"
                  value={formatMoney(invoice.total, invoice.currency)}
                  confidence={conf.total}
                  bbox={invoice.field_bbox?.total}
                  field="total"
                  show={showSource}
                />
              </tbody>
            </table>
          </div>

          <h3>Lines</h3>
          {(invoice.lines ?? []).length === 0 ? (
            <p className="muted">No lines extracted.</p>
          ) : (
            <div className="table-wrap" tabIndex={0} role="region" aria-label="Invoice line items">
              <table>
                <thead>
                  <tr>
                    <th scope="col">#</th>
                    <th scope="col">SKU</th>
                    <th scope="col">Description</th>
                    <th scope="col">Qty</th>
                    <th scope="col">Unit price</th>
                    <th scope="col">Amount</th>
                    <th scope="col">Confidence</th>
                  </tr>
                </thead>
                <tbody>
                  {invoice.lines?.map((line) => (
                    <tr key={line.line_no}>
                      <td>{line.line_no}</td>
                      <td className="line-sku">
                        {line.sku ?? "—"}
                        {invoice.field_bbox?.[`lines.${line.line_no}.sku`] && (
                          <button
                            type="button"
                            className="source-link"
                            onClick={(event) => {
                              const field = `lines.${line.line_no}.sku`;
                              const box = invoice.field_bbox?.[field];
                              if (box)
                                showSource({
                                  field,
                                  label: `Line ${line.line_no}`,
                                  page: box.page + 1,
                                }, event.currentTarget);
                            }}
                          >
                            Show line {line.line_no}
                          </button>
                        )}
                      </td>
                      <td>{line.description ?? "—"}</td>
                      <td className="amount">{line.qty ?? "—"}</td>
                      <td className="amount">
                        {formatMoney(line.unit_price, invoice.currency)}
                      </td>
                      <td className="amount">
                        {formatMoney(line.amount, invoice.currency)}
                      </td>
                      <td>
                        <ConfidenceChip
                          value={line.field_confidence?.unit_price}
                        />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {editable && showForm ? (
            <CorrectFieldsForm
              invoice={invoice}
              onDone={() => setShowForm(false)}
            />
          ) : null}
        </section>
      </div>

      <section className="card" aria-label="Match results">
        <h2>
          Match results{" "}
          {invoice.match?.outcome ? (
            <StatusBadge
              status={
                invoice.match.outcome === "clear" ? "matched" : "exception"
              }
            />
          ) : null}
        </h2>
        <p className="muted">
          PO means purchase order. GRN means goods receipt note.<br />
          Engine {invoice.match?.engine_version ?? "—"} · Rules{" "}
          {invoice.match?.rules_version ?? "—"}
        </p>
        {poRepaired ? (
          <p role="status" className="card">
            PO number repaired from OCR: {poRaw ?? "printed value not recorded"}{" "}
            → {invoice.po_number ?? "—"}. The printed value was read as “P0-…”,
            not “PO-…”.
          </p>
        ) : null}
        {findings.length === 0 ? (
          <div className="table-wrap" tabIndex={0} role="region" aria-label="Match checks">
            <table>
              <thead>
                <tr>
                  <th scope="col">Check</th>
                  <th scope="col">Result</th>
                </tr>
              </thead>
              <tbody>
                {MATCH_LEGS.map((leg) => (
                  <tr key={leg}>
                    <td>{leg}</td>
                    <td>
                      <StatusBadge status="matched" />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="table-wrap" tabIndex={0} role="region" aria-label="Match comparisons">
            <table>
              <thead>
                <tr>
                  <th scope="col">Reason</th>
                  <th scope="col">Severity</th>
                  <th scope="col">Comparison</th>
                  <th scope="col" style={{ textAlign: "right" }}>
                    Variance
                  </th>
                </tr>
              </thead>
              <tbody>
                {findings.map((finding, i) => (
                  <tr key={`${finding.reason_code}-${i}`}>
                    <td>{reasonLabel(finding.reason_code)}</td>
                    <td>
                      <SeverityBadge severity={finding.severity} />
                    </td>
                    <td>{comparisonText(finding, invoice.currency) ?? "—"}</td>
                    <td className="amount" style={{ textAlign: "right" }}>
                      {formatVariance(
                        finding.reason_code,
                        finding.variance_amount,
                        invoice.currency,
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <section className="card" aria-label="Exceptions for this invoice">
        <h2>Exceptions</h2>
        {!invoice.exceptions && (exceptionsFailed || exceptionsData?.next_cursor) ? (
          <p role="alert">The full list is unavailable. <Link href="/exceptions">Review the exceptions queue</Link></p>
        ) : !invoice.exceptions && exceptionsPending ? (
          <LoadingSkeleton />
        ) : exceptions.length === 0 ? (
          <EmptyState message="No exceptions on this invoice." />
        ) : (
          <div className="table-wrap" tabIndex={0} role="region" aria-label="Exception results">
            <table>
              <thead>
                <tr>
                  <th scope="col">Reason</th>
                  <th scope="col">Severity</th>
                  <th scope="col">Status</th>
                  <th scope="col">Variance</th>
                </tr>
              </thead>
              <tbody>
                {exceptions.map((exc) => (
                  <tr key={exc.id}>
                    <td>
                      <Link href={`/exceptions/${exc.id}`}>
                        {reasonLabel(exc.reason_code)}
                      </Link>
                    </td>
                    <td>
                      <SeverityBadge severity={exc.severity} />
                    </td>
                    <td>
                      <StatusBadge status={exc.status} />
                    </td>
                    <td className="amount">
                      {formatVariance(
                        exc.reason_code,
                        exc.variance_amount,
                        invoice.currency,
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}

function CorrectFieldsForm({
  invoice,
  onDone,
}: {
  invoice: Invoice;
  onDone: () => void;
}) {
  const queryClient = useQueryClient();
  const { showToast } = useToast();
  const [number, setNumber] = useState(invoice.invoice_number ?? "");
  const [date, setDate] = useState(invoice.invoice_date ?? "");
  const [poNumber, setPoNumber] = useState(invoice.po_number ?? "");
  const [vendorId, setVendorId] = useState(invoice.vendor_id ?? "");
  const [currency, setCurrency] = useState(invoice.currency ?? "");
  const [subtotal, setSubtotal] = useState(invoice.subtotal ?? "");
  const [taxTotal, setTaxTotal] = useState(invoice.tax_total ?? "");
  const [total, setTotal] = useState(invoice.total ?? "");
  const [lines, setLines] = useState<LineDraft[]>(
    (invoice.lines ?? []).map((ln) => ({
      line_no: ln.line_no,
      sku: ln.sku ?? "",
      description: ln.description ?? "",
      qty: ln.qty ?? "",
      unit_price: ln.unit_price ?? "",
      amount: ln.amount ?? "",
      tax_rate: ln.tax_rate ?? "",
    })),
  );
  const [error, setError] = useState<string | null>(null);

  const { data: vendorsData } = useQuery({
    queryKey: ["vendors"],
    queryFn: listVendors,
  });
  const vendors = vendorsData?.items ?? [];

  function updateLine(index: number, patch: Partial<LineDraft>) {
    setLines((prev) =>
      prev.map((ln, i) => (i === index ? { ...ln, ...patch } : ln)),
    );
  }

  function addLine() {
    const nextNo = lines.reduce((max, ln) => Math.max(max, ln.line_no), 0) + 1;
    setLines((prev) => [
      ...prev,
      {
        line_no: nextNo,
        sku: "",
        description: "",
        qty: "",
        unit_price: "",
        amount: "",
        tax_rate: "",
      },
    ]);
  }

  function removeLine(index: number) {
    setLines((prev) => prev.filter((_, i) => i !== index));
  }

  const save = useMutation({
    mutationFn: () =>
      patchInvoiceFields(invoice.id, {
        invoice_number: number || null,
        invoice_date: date || null,
        po_number: poNumber || null,
        vendor_id: vendorId || null,
        currency: currency || null,
        subtotal: subtotal || null,
        tax_total: taxTotal || null,
        total: total || null,
        lines: lines.map((ln) => ({
          line_no: ln.line_no,
          sku: ln.sku || null,
          description: ln.description || null,
          qty: ln.qty || null,
          unit_price: ln.unit_price || null,
          amount: ln.amount || null,
          tax_rate: ln.tax_rate || null,
        })),
      }),
    onSuccess: (updated) => {
      queryClient.setQueryData(["invoice", invoice.id], updated);
      // Corrections re-run the match and can create exceptions; refresh
      // the separate exceptions query or the list below stays stale.
      void queryClient.invalidateQueries({
        queryKey: ["exceptions", "invoice", invoice.id],
      });
      showToast("Fields corrected; match re-run.");
      onDone();
    },
    onError: (err) => {
      setError(
        err instanceof ApiError ? err.message : "Saving corrections failed.",
      );
    },
  });

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    save.mutate();
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="card"
      aria-label="Correct extracted fields"
      style={{ marginTop: 16 }}
    >
      <h3>Correct extracted fields</h3>
      <p>Check all values and lines against the original. Saving confirms the fields you submit and runs matching again.</p>
      <p className="muted">
        Corrections re-run the deterministic match and are recorded in the audit
        trail with their old and new values. The AI never changes amounts — you
        do.
      </p>
      <div className="field">
        <label htmlFor="cf-number">Invoice number</label>
        <input
          id="cf-number"
          value={number}
          onChange={(e) => setNumber(e.target.value)}
        />
      </div>
      <div className="field">
        <label htmlFor="cf-date">Invoice date</label>
        <input
          id="cf-date"
          type="date"
          value={date}
          onChange={(e) => setDate(e.target.value)}
        />
      </div>
      <div className="field">
        <label htmlFor="cf-po">PO number</label>
        <input
          id="cf-po"
          value={poNumber}
          onChange={(e) => setPoNumber(e.target.value)}
          placeholder="PO-2026-0001"
        />
      </div>
      <div className="field">
        <label htmlFor="cf-vendor">Vendor</label>
        <select
          id="cf-vendor"
          value={vendorId}
          onChange={(e) => setVendorId(e.target.value)}
        >
          <option value="">Keep current vendor</option>
          {vendors.map((v) => (
            <option key={v.id} value={v.id}>
              {v.name}
            </option>
          ))}
        </select>
      </div>
      <div className="field">
        <label htmlFor="cf-currency">Currency</label>
        <input
          id="cf-currency"
          value={currency}
          onChange={(e) => setCurrency(e.target.value)}
        />
      </div>
      <div className="field">
        <label htmlFor="cf-subtotal">Subtotal</label>
        <input
          id="cf-subtotal"
          inputMode="decimal"
          value={subtotal}
          onChange={(e) => setSubtotal(e.target.value)}
        />
      </div>
      <div className="field">
        <label htmlFor="cf-tax">Tax total</label>
        <input
          id="cf-tax"
          inputMode="decimal"
          value={taxTotal}
          onChange={(e) => setTaxTotal(e.target.value)}
        />
      </div>
      <div className="field">
        <label htmlFor="cf-total">Total</label>
        <input
          id="cf-total"
          inputMode="decimal"
          value={total}
          onChange={(e) => setTotal(e.target.value)}
        />
      </div>

      <h4 style={{ marginTop: 16 }}>Lines</h4>
      {lines.length === 0 ? (
        <p className="muted">No lines — add one below.</p>
      ) : (
        <div className="table-wrap" tabIndex={0} role="region" aria-label="Line corrections">
          <table>
            <thead>
              <tr>
                <th scope="col">SKU</th>
                <th scope="col">Description</th>
                <th scope="col">Qty</th>
                <th scope="col">Unit price</th>
                <th scope="col">Amount</th>
                <th scope="col">Tax %</th>
                <th scope="col">
                  <span className="sr-only">Remove</span>
                </th>
              </tr>
            </thead>
            <tbody>
              {lines.map((ln, i) => (
                <tr key={ln.line_no}>
                  <td>
                    <input
                      aria-label={`Line ${ln.line_no} SKU`}
                      value={ln.sku}
                      onChange={(e) => updateLine(i, { sku: e.target.value })}
                    />
                  </td>
                  <td>
                    <input
                      aria-label={`Line ${ln.line_no} description`}
                      value={ln.description}
                      onChange={(e) =>
                        updateLine(i, { description: e.target.value })
                      }
                    />
                  </td>
                  <td>
                    <input
                      aria-label={`Line ${ln.line_no} quantity`}
                      inputMode="decimal"
                      value={ln.qty}
                      onChange={(e) => updateLine(i, { qty: e.target.value })}
                    />
                  </td>
                  <td>
                    <input
                      aria-label={`Line ${ln.line_no} unit price`}
                      inputMode="decimal"
                      value={ln.unit_price}
                      onChange={(e) =>
                        updateLine(i, { unit_price: e.target.value })
                      }
                    />
                  </td>
                  <td>
                    <input
                      aria-label={`Line ${ln.line_no} amount`}
                      inputMode="decimal"
                      value={ln.amount}
                      onChange={(e) =>
                        updateLine(i, { amount: e.target.value })
                      }
                    />
                  </td>
                  <td>
                    <input
                      aria-label={`Line ${ln.line_no} tax rate`}
                      inputMode="decimal"
                      value={ln.tax_rate}
                      onChange={(e) =>
                        updateLine(i, { tax_rate: e.target.value })
                      }
                    />
                  </td>
                  <td>
                    <button
                      type="button"
                      className="button button-secondary"
                      aria-label={`Remove line ${ln.line_no}`}
                      onClick={() => removeLine(i)}
                    >
                      Remove
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <div style={{ marginTop: 8 }}>
        <button
          type="button"
          className="button button-secondary"
          onClick={addLine}
        >
          Add line
        </button>
      </div>
      {error ? (
        <p className="field-error" role="alert">
          {error}
        </p>
      ) : null}
      <button type="submit" className="button" disabled={save.isPending}>
        Save corrections
      </button>
    </form>
  );
}

interface LineDraft {
  line_no: number;
  sku: string;
  description: string;
  qty: string;
  unit_price: string;
  amount: string;
  tax_rate: string;
}
