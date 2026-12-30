"use client";

import { useQuery } from "@tanstack/react-query";
import { FileUp, UploadCloud, X } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useMemo, useRef, useState, type DragEvent, type FormEvent } from "react";

import {
  ApiError,
  exportInvoicesCsvUrl,
  formatMoney,
  listInvoices,
  listVendors,
  uploadInvoice,
  type InvoiceFilters,
} from "../../../lib/api";
import { formatDate } from "../../../lib/dates";
import { useAuth } from "../../../lib/auth";
import { activeMembership } from "../../../lib/membership";
import { Pagination, usePages } from "../../../components/Pagination";
import { TrialSamples, useTrialSamples } from "../../../components/TrialSamples";
import { EmptyState } from "../../../components/EmptyState";
import { LoadingSkeleton } from "../../../components/LoadingSkeleton";
import { PageHeader } from "../../../components/PageHeader";
import { StatusBadge } from "../../../components/StatusBadge";
import { useToast } from "../../../components/Toast";

const ACCEPTED_EXTENSIONS = [".pdf", ".png", ".jpg", ".jpeg", ".txt"];
const MAX_BYTES = 10 * 1024 * 1024;

function formatFileSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

/** Invoices list + upload (PRD US-1/US-2, API.md §4).
 *  Upload: multipart, ≤ 10 MB, PDF/PNG/JPG/TXT only. Text-layer PDFs
 *  and TXT files are read automatically; scanned PDFs, PNG, and JPG
 *  images have no text to read and go to manual entry. A 409
 *  DUPLICATE_FILE links to the original invoice instead of silently
 *  failing.
 *  Vendor names come from the master-data vendors list: the list
 *  endpoint returns `vendor_id` but no vendor name, so the page
 *  joins them client-side rather than showing an empty column. */
export default function InvoicesPage() {
  const { user } = useAuth();
  const membership = user && activeMembership(user);
  const router = useRouter();
  const { showToast } = useToast();
  const fileRef = useRef<HTMLInputElement>(null);
  const [status, setStatus] = useState("");
  const [query, setQuery] = useState("");
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [showMoreFilters, setShowMoreFilters] = useState(false);
  const activeDateFilters = (dateFrom ? 1 : 0) + (dateTo ? 1 : 0);
  const [sort, setSort] = useState("-created_at");
  const pages = usePages();
  const samples = useTrialSamples(membership?.is_trial ? membership.tenant_id : undefined);
  const sampleById = new Map(samples.data?.items.map(({id,label}) => [id,label]));
  const badDates = !!dateFrom && !!dateTo && dateTo < dateFrom;
  const filtered = !!(query || status || activeDateFilters || sort !== "-created_at");
  const canUpload = membership && ["ap_clerk", "approver", "admin"].includes(membership.role) && !membership.is_trial;
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [dragging, setDragging] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [duplicateOf, setDuplicateOf] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [exportError, setExportError] = useState<string | null>(null);

  // CSV export goes through fetch (not a plain link) so the blob
  // can be downloaded; the BFF proxy attaches the session's Bearer
  // token server-side, so no token is needed here.
  async function handleExportCsv() {
    if (badDates) return;
    setExportError(null);
    setExporting(true);
    try {
      const res = await fetch(exportInvoicesCsvUrl(filters));
      if (!res.ok) throw new Error(`Export failed (${res.status})`);
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = "invoices.csv";
      anchor.click();
      URL.revokeObjectURL(url);
    } catch {
      setExportError("CSV export failed. Check your connection and try again.");
    } finally {
      setExporting(false);
    }
  }

  const filters: InvoiceFilters = {
    status: status || undefined,
    q: query.trim() || undefined,
    date_from: dateFrom || undefined,
    date_to: dateTo || undefined,
    sort,
    limit: 25,
    cursor: pages.cursor,
  };
  const { data, isPending, isError, error, refetch } = useQuery({
    enabled: !badDates,
    queryKey: ["invoices", filters],
    queryFn: () => listInvoices(filters),
  });
  const { data: vendors, isPending: vendorsPending } = useQuery({
    queryKey: ["vendors"],
    queryFn: listVendors,
    staleTime: 5 * 60 * 1000,
  });
  const vendorNameById = useMemo(
    () => new Map((vendors?.items ?? []).map((v) => [v.id, v.name])),
    [vendors],
  );

  function validateFile(file: File): string | null {
    const ext = file.name.slice(file.name.lastIndexOf(".")).toLowerCase();
    if (!ACCEPTED_EXTENSIONS.includes(ext)) {
      return `Unsupported file type. Accepted: PDF, PNG, JPG, TXT (got ${ext || "no extension"}).`;
    }
    if (file.size > MAX_BYTES) return "File is too large. Maximum size is 10 MB.";
    return null;
  }

  function pickFile(file: File | undefined) {
    setUploadError(null);
    setDuplicateOf(null);
    if (!file) return;
    const problem = validateFile(file);
    if (problem) {
      setUploadError(problem);
      setSelectedFile(null);
      // Clear the input too, so submit cannot fall back to the rejected file.
      if (fileRef.current) fileRef.current.value = "";
      return;
    }
    setSelectedFile(file);
  }

  function handleDrop(event: DragEvent) {
    event.preventDefault();
    setDragging(false);
    pickFile(event.dataTransfer.files?.[0]);
  }

  function clearFile() {
    setSelectedFile(null);
    setUploadError(null);
    setDuplicateOf(null);
    if (fileRef.current) fileRef.current.value = "";
  }

  async function handleUpload(event: FormEvent) {
    event.preventDefault();
    const file = selectedFile ?? fileRef.current?.files?.[0];
    if (!file) {
      // A selection-time validation message (unsupported type, too large)
      // stays put; the hint only appears when nothing was chosen at all.
      if (!uploadError) setUploadError("Choose a file first.");
      return;
    }
    // Re-validate: the input can still hold a file that selection-time
    // validation rejected (jsdom keeps files after value is cleared).
    const problem = validateFile(file);
    if (problem) {
      setUploadError(problem);
      return;
    }
    setUploadError(null);
    setDuplicateOf(null);
    setUploading(true);
    try {
      const created = await uploadInvoice(file);
      showToast(`Invoice ${created.invoice_number ?? created.id} uploaded.`);
      router.push(`/invoices/${created.id}`);
    } catch (err) {
      if (err instanceof ApiError && err.code === "DUPLICATE_FILE") {
        const details =
          typeof err.details === "object" && err.details !== null
            ? (err.details as { duplicate_of?: string })
            : {};
        setDuplicateOf(details.duplicate_of ?? null);
        setUploadError("This file was already uploaded.");
      } else if (err instanceof ApiError) {
        setUploadError(`${err.message}${err.requestId ? ` (request ${err.requestId})` : ""}`);
      } else {
        setUploadError("Upload failed. Check your connection and try again.");
      }
    } finally {
      setUploading(false);
    }
  }

  function reset() {
    setStatus("");
    setQuery("");
    setSort("-created_at");
    setDateFrom("");
    setDateTo("");
    setExportError(null);
    pages.reset();
  }

  return (
    <div>
      <PageHeader
        title="Invoices"
        subtitle={canUpload ? "Upload or find a supplier invoice to review." : "Open an invoice to check its details and matching results."}
        actions={
          <button
            type="button"
            className="button button-secondary"
            disabled={exporting || badDates}
            onClick={handleExportCsv}
          >
            {exporting ? "Preparing CSV…" : "Download CSV"}
          </button>
        }
      />
      {exportError ? (
        <p className="field-error" role="alert">
          {exportError}
        </p>
      ) : null}

      {membership?.is_trial ? <TrialSamples samples={samples} /> : canUpload ? (
      <section className="card" aria-label="Upload an invoice">
        <h2>Upload an invoice</h2>
        <form onSubmit={handleUpload}>
          <label
            className={`dropzone${dragging ? " dropzone-dragging" : ""}`}
            htmlFor="invoice-file"
            onDragOver={(e) => {
              e.preventDefault();
              setDragging(true);
            }}
            onDragLeave={() => setDragging(false)}
            onDrop={handleDrop}
          >
            <UploadCloud size={24} aria-hidden="true" />
            <span className="dropzone-title">Drop a file here, or choose one</span>
            <span className="dropzone-sub">
              PDF, PNG, JPG or TXT, max 10 MB. Text-layer PDFs and TXT files
              are read automatically; scanned PDFs, PNG, and JPG images have
              no text to read, so they are saved for manual entry.
            </span>
            <input
              id="invoice-file"
              ref={fileRef}
              type="file"
              accept=".pdf,.png,.jpg,.jpeg,.txt"
              className="sr-only"
              aria-label="Invoice file (PDF, PNG, JPG or TXT, max 10 MB)"
              aria-describedby={uploadError ? "upload-error" : undefined}
              onChange={(e) => pickFile(e.target.files?.[0])}
            />
          </label>
          {selectedFile ? (
            <p className="file-chip">
              <FileUp size={16} aria-hidden="true" />
              {selectedFile.name} · {formatFileSize(selectedFile.size)}
              <button
                type="button"
                className="button button-ghost button-sm"
                onClick={clearFile}
                aria-label={`Remove ${selectedFile.name}`}
              >
                <X size={16} aria-hidden="true" />
                Remove
              </button>
            </p>
          ) : null}
          {uploadError ? (
            <p id="upload-error" className="field-error" role="alert">
              {uploadError}{" "}
              {duplicateOf ? (
                <Link href={`/invoices/${duplicateOf}`}>View the original invoice.</Link>
              ) : null}
            </p>
          ) : null}
          <div style={{ marginTop: 12 }}>
            <button type="submit" className="button" disabled={uploading}>
              {uploading ? "Uploading…" : "Upload invoice"}
            </button>
          </div>
        </form>
      </section>

      ) : null}
      <section className="card filters" aria-label="Filter invoices">
        <div className="grid-3">
          <div className="field">
            <label htmlFor="filter-status">Status</label>
            <select
              id="filter-status"
              value={status}
              onChange={(e) => {
                setStatus(e.target.value);
                pages.reset();
              }}
            >
              <option value="">All statuses</option>
              <option value="matched">Matched</option>
              <option value="exception">Exception</option>
              <option value="approved">Approved</option>
              <option value="rejected">Rejected</option>
              <option value="posted">Posted</option>
              <option value="failed">Failed</option>
              <option value="extracting">Extracting</option>
            </select>
          </div>
          <div className="field">
            <label htmlFor="filter-q">Search</label>
            <input
              id="filter-q"
              type="search"
              placeholder="Invoice number…"
              value={query}
              onChange={(e) => {
                setQuery(e.target.value);
                pages.reset();
              }}
            />
          </div>
          <div className="field">
            <label htmlFor="filter-sort">Sort</label>
            <select
              id="filter-sort"
              value={sort}
              onChange={(e) => {
                setSort(e.target.value);
                pages.reset();
              }}
            >
              <option value="-created_at">Newest first</option>
              <option value="created_at">Oldest first</option>
            </select>
          </div>
        </div>
        <div className="filter-options">
          <button
            type="button"
            className="button button-secondary"
            aria-expanded={showMoreFilters}
            aria-controls="more-filters"
            onClick={() => setShowMoreFilters((v) => !v)}
          >
            More filters{activeDateFilters ? ` (${activeDateFilters})` : ""}
          </button>
          {filtered && <button type="button" className="button button-ghost" onClick={reset}>Clear filters</button>}
        </div>
        {showMoreFilters ? (
          <div id="more-filters" className="grid-3" style={{ marginTop: 12 }}>
            <div className="field">
              <label htmlFor="filter-from">From date</label>
              <input
                id="filter-from"
                type="date"
                value={dateFrom}
                onChange={(e) => {
                  setDateFrom(e.target.value);
                  pages.reset();
                }}
              />
            </div>
            <div className="field">
              <label htmlFor="filter-to">To date</label>
              <input
                id="filter-to"
                aria-invalid={badDates || undefined}
                aria-describedby={badDates ? "date-warning" : undefined}
                type="date"
                value={dateTo}
                onChange={(e) => {
                  setDateTo(e.target.value);
                  pages.reset();
                }}
              />
            </div>
          </div>
        ) : null}
      </section>

      {badDates ? (
        <p role="alert" className="error-box" id="date-warning">Choose an end date on or after the start date.</p>
      ) : isPending ? (
        <LoadingSkeleton />
      ) : isError ? (
        <div className="error-box" role="alert">
          Invoices could not be loaded. <button type="button" className="button button-secondary" onClick={() => void refetch()}>Retry</button>
          {error instanceof ApiError && error.requestId ? ` Request ${error.requestId}.` : ""}
        </div>
      ) : data.items.length === 0 ? (
        <EmptyState message={membership?.is_trial ? "No matching samples. Clear the filters or use the practice links above." : "No invoices match. Try another number or clear the filters."} />
      ) : (
        <section aria-live="polite">
          <p className="muted">Showing {data.items.length} invoice{data.items.length === 1 ? "" : "s"}{data.next_cursor ? " — more invoices match these filters; use Next to see them." : ""}.</p>
          <div className="table-wrap">
            <table className="invoice-list">
              <thead>
                <tr>
                  <th scope="col">Invoice</th>
                  <th scope="col">Vendor</th>
                  <th scope="col">Date</th>
                  <th scope="col" style={{ textAlign: "right" }}>
                    Total
                  </th>
                  <th scope="col">Status</th>
                </tr>
              </thead>
              <tbody>
                {data.items.map((invoice) => (
                  <tr key={invoice.id}>
                    <td>
                      <Link href={`/invoices/${invoice.id}`}>
                        {invoice.invoice_number ?? invoice.id}
                        {sampleById.has(invoice.id) && <small className="sample-label">{sampleById.get(invoice.id)}</small>}
                      </Link>
                    </td>
                    <td>
                      <span className="compact-label">Vendor</span>{invoice.vendor?.name ??
                        (invoice.vendor_id ? (
                          // While the vendors lookup is still loading,
                          // the name is unknown — not "Unknown vendor".
                          // Saying so would misread a loading state as
                          // a data fact.
                          vendorsPending ? (
                            <span className="muted">Loading…</span>
                          ) : (
                            vendorNameById.get(invoice.vendor_id) ?? (
                              <span className="muted">Unknown vendor</span>
                            )
                          )
                        ) : (
                          <span className="muted">Not identified</span>
                        ))}
                    </td>
                    <td><span className="compact-label">Date</span>{invoice.invoice_date ? formatDate(invoice.invoice_date) : "—"}</td>
                    <td className="amount" style={{ textAlign: "right" }}>
                      <span className="compact-label">Total</span>{formatMoney(invoice.total, invoice.currency)}
                    </td>
                    <td>
                      <StatusBadge status={invoice.status} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
      {!badDates && !isPending && <Pagination pages={pages} next={data?.next_cursor} />}
    </div>
  );
}
