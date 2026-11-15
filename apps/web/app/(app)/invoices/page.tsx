"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useRef, useState, type FormEvent } from "react";

import {
  ApiError,
  exportInvoicesCsvUrl,
  formatMoney,
  getToken,
  listInvoices,
  uploadInvoice,
  type InvoiceFilters,
} from "../../../lib/api";
import { EmptyState } from "../../../components/EmptyState";
import { LoadingSkeleton } from "../../../components/LoadingSkeleton";
import { StatusBadge } from "../../../components/StatusBadge";
import { useToast } from "../../../components/Toast";

const ACCEPTED_EXTENSIONS = [".pdf", ".png", ".jpg", ".jpeg", ".txt"];
const MAX_BYTES = 10 * 1024 * 1024;

/** Invoices list + upload (PRD US-1/US-2, API.md §4).
 *  Upload: multipart, ≤ 10 MB, PDF/PNG/JPG/TXT only. A 409 DUPLICATE_FILE
 *  links to the original invoice instead of silently failing. */
export default function InvoicesPage() {
  const router = useRouter();
  const { showToast } = useToast();
  const fileRef = useRef<HTMLInputElement>(null);
  const [status, setStatus] = useState("");
  const [query, setQuery] = useState("");
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [sort, setSort] = useState("-created_at");
  const [cursor, setCursor] = useState<string | undefined>(undefined);
  const [cursorStack, setCursorStack] = useState<string[]>([]);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [duplicateOf, setDuplicateOf] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [exportError, setExportError] = useState<string | null>(null);

  // CSV export goes through fetch (not a plain link) so the Bearer token
  // is sent; the response is downloaded as a blob.
  async function handleExportCsv() {
    setExportError(null);
    setExporting(true);
    try {
      const token = getToken();
      const res = await fetch(exportInvoicesCsvUrl(filters), {
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });
      if (!res.ok) throw new Error(`Export failed (${res.status})`);
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = "invoices.csv";
      anchor.click();
      URL.revokeObjectURL(url);
    } catch {
      setExportError("CSV export failed. Check the API is running and try again.");
    } finally {
      setExporting(false);
    }
  }

  const filters: InvoiceFilters = {
    status: status || undefined,
    q: query || undefined,
    date_from: dateFrom || undefined,
    date_to: dateTo || undefined,
    sort,
    limit: 25,
    cursor,
  };
  const { data, isPending, isError, error } = useQuery({
    queryKey: ["invoices", filters],
    queryFn: () => listInvoices(filters),
  });

  async function handleUpload(event: FormEvent) {
    event.preventDefault();
    setUploadError(null);
    setDuplicateOf(null);
    const file = fileRef.current?.files?.[0];
    if (!file) {
      setUploadError("Choose a file first.");
      return;
    }
    const ext = file.name.slice(file.name.lastIndexOf(".")).toLowerCase();
    if (!ACCEPTED_EXTENSIONS.includes(ext)) {
      setUploadError(
        `Unsupported file type. Accepted: PDF, PNG, JPG, TXT (got ${ext || "no extension"}).`,
      );
      return;
    }
    if (file.size > MAX_BYTES) {
      setUploadError("File is too large. Maximum size is 10 MB.");
      return;
    }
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
        setUploadError("Upload failed. Check the API is running and try again.");
      }
    } finally {
      setUploading(false);
    }
  }

  function nextPage() {
    if (data?.next_cursor) {
      setCursorStack((prev) => [...prev, cursor ?? ""]);
      setCursor(data.next_cursor);
    }
  }

  function prevPage() {
    setCursorStack((prev) => {
      const next = [...prev];
      const last = next.pop();
      setCursor(last || undefined);
      return next;
    });
  }

  return (
    <div>
      <h1>Invoices</h1>

      <section className="card" aria-label="Upload an invoice">
        <h2>Upload an invoice</h2>
        <form onSubmit={handleUpload}>
          <div className="field">
            <label htmlFor="invoice-file">Invoice file (PDF, PNG, JPG or TXT, max 10 MB)</label>
            <input
              id="invoice-file"
              ref={fileRef}
              type="file"
              accept=".pdf,.png,.jpg,.jpeg,.txt"
              aria-describedby="upload-error"
            />
          </div>
          {uploadError ? (
            <p id="upload-error" className="field-error" role="alert">
              {uploadError}{" "}
              {duplicateOf ? (
                <Link href={`/invoices/${duplicateOf}`}>View the original invoice.</Link>
              ) : null}
            </p>
          ) : null}
          <button type="submit" className="button" disabled={uploading}>
            {uploading ? "Uploading…" : "Upload and extract"}
          </button>
        </form>
      </section>

      <section className="card" aria-label="Filters">
        <div className="grid-3">
          <div className="field">
            <label htmlFor="filter-status">Status</label>
            <select
              id="filter-status"
              value={status}
              onChange={(e) => {
                setStatus(e.target.value);
                setCursor(undefined);
                setCursorStack([]);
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
              placeholder="Invoice number, vendor…"
              value={query}
              onChange={(e) => {
                setQuery(e.target.value);
                setCursor(undefined);
                setCursorStack([]);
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
                setCursor(undefined);
                setCursorStack([]);
              }}
            >
              <option value="-created_at">Newest first</option>
              <option value="created_at">Oldest first</option>
            </select>
          </div>
          <div className="field">
            <label htmlFor="filter-from">From date</label>
            <input
              id="filter-from"
              type="date"
              value={dateFrom}
              onChange={(e) => {
                setDateFrom(e.target.value);
                setCursor(undefined);
                setCursorStack([]);
              }}
            />
          </div>
          <div className="field">
            <label htmlFor="filter-to">To date</label>
            <input
              id="filter-to"
              type="date"
              value={dateTo}
              onChange={(e) => {
                setDateTo(e.target.value);
                setCursor(undefined);
                setCursorStack([]);
              }}
            />
          </div>
          <div className="field">
            <label htmlFor="export-csv">Export</label>
            <button
              id="export-csv"
              type="button"
              className="button button-secondary"
              disabled={exporting}
              onClick={handleExportCsv}
            >
              {exporting ? "Preparing CSV…" : "Download CSV"}
            </button>
            {exportError ? (
              <p className="field-error" role="alert">
                {exportError}
              </p>
            ) : null}
          </div>
        </div>
      </section>

      {isPending ? (
        <LoadingSkeleton />
      ) : isError ? (
        <div className="error-box" role="alert">
          Invoices could not be loaded. Nothing was posted.
          {error instanceof ApiError && error.requestId ? ` Request ${error.requestId}.` : ""}
        </div>
      ) : data.items.length === 0 ? (
        <EmptyState message="No invoices match these filters. Upload an invoice to begin." />
      ) : (
        <section aria-live="polite">
          <div className="table-wrap"><table>
            <thead>
              <tr>
                <th scope="col">Invoice</th>
                <th scope="col">Vendor</th>
                <th scope="col">Date</th>
                <th scope="col">Total</th>
                <th scope="col">Status</th>
                <th scope="col">Match</th>
              </tr>
            </thead>
            <tbody>
              {data.items.map((invoice) => (
                <tr key={invoice.id}>
                  <td>
                    <Link href={`/invoices/${invoice.id}`}>
                      {invoice.invoice_number ?? invoice.id}
                    </Link>
                  </td>
                  <td>{invoice.vendor?.name ?? "—"}</td>
                  <td>{invoice.invoice_date ?? "—"}</td>
                  <td className="amount">{formatMoney(invoice.total, invoice.currency)}</td>
                  <td>
                    <StatusBadge status={invoice.status} />
                  </td>
                  <td>{invoice.match?.outcome ?? "—"}</td>
                </tr>
              ))}
            </tbody>
          </table></div>
          <div style={{ display: "flex", gap: 8, marginTop: 12 }}>
            <button
              type="button"
              className="button button-secondary"
              disabled={cursorStack.length === 0}
              onClick={prevPage}
            >
              Previous
            </button>
            <button
              type="button"
              className="button button-secondary"
              disabled={!data.next_cursor}
              onClick={nextPage}
            >
              Next
            </button>
          </div>
        </section>
      )}
    </div>
  );
}
