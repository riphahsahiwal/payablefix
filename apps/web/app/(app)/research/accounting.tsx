import { useEffect, useMemo, useRef, useState } from "react";
import { ApiError } from "../../../lib/api";
import styles from "./research.module.css";

type Sheet = Record<string, string>;
type Input = { as_of: string; files: Sheet };
export type Packet = Input & { reports: Record<string, Sheet[]> };
type Load = (body?: Input) => Promise<Packet>;
const labels: Sheet = {
  summary: "Overview",
  reconciliation: "Reconciliation",
  exposure: "Credit exposure",
  aging: "Customer aging",
  signals: "Review signals",
  billing: "Billing",
  receivables: "Receivables",
  cash: "Cash allocation",
  settlements: "Settlements",
  journals: "Journals",
  balances: "Account balances",
  mapping: "Account suggestions",
  scans: "Scan review",
  language: "Language and FX",
};
const names: Sheet = {
  sales: "Sales",
  invoices: "Invoices",
  payments: "Payments",
  batches: "Processor batches",
  deposits: "Bank deposits",
  accounts: "Approved accounts",
  entries: "Journal entries",
  examples: "Prior account examples",
  requests: "Mapping requests",
  scans: "Scan fields",
  amounts: "Original amounts",
};
const descriptions: Sheet = {
  reconciliation:
    "Check each currency separately. Compare incoming cash with proposals and unapplied amounts. Compare net settlements with bank deposits. Review held ledger accounts even when totals agree.",
  exposure:
    "Each row covers one currency. Overdue and largest customer shares use all positive balances, including holds. Unknown due dates are excluded from the overdue amount.",
  aging:
    "Positive balances by customer and currency. On hold is included in the age columns. Do not add it twice.",
  signals:
    "Check the source before acting. A repeated amount and due date can be legitimate. These signals never change a balance.",
  summary:
    "Outstanding and overdue amounts include disputed positive balances before proposals. Held rows count exceptions across the reports. Never add different currencies.",
  billing:
    "Eligible units equal accepted deliveries less returns and prior billed units. Confirm all references before drafting.",
  receivables:
    "Open balances deduct credits and settlements once. Holds are excluded from cash suggestions. Reminders are disabled.",
  cash: "Candidates rank by balance difference for the same customer and currency. Proposals do not change any balance.",
  settlements:
    "Expected proceeds deduct refunds, fees, withholding, reserve and tax. A positive residual is a shortfall.",
  journals:
    "Check each journal from the first day of the selected month through the cutoff. Verify classification separately.",
  balances:
    "Opening plus valid debit movement less credits should match the closing balance. Held journals are excluded.",
  mapping:
    "Suggestions cite prior examples from active accounts. A tie at the cutoff or fewer than three matches results in a hold.",
  scans:
    "Inspect fields below 90% confidence or with unreadable numbers. A correction requires a reviewer alias. Original values remain visible.",
  language:
    "Original Urdu and English amounts appear beside normalized values. PKR equivalents use only the supplied rate.",
};

type Download = (
  input: Input,
  report: string,
  kind: "pdf" | "xlsx",
  signal: AbortSignal,
) => Promise<void>;
const advice: Sheet = {
  sales:
    "Use D1:40+D2:20 for two deliveries. Net quantities already include returns.",
  invoices:
    "Use a dash when there is no dispute. Enter gross, credits and settlements separately.",
  payments:
    "Use D+E to reference two invoices. Use a dash for an unreferenced payment.",
  batches: "Enter positive deductions in the batch currency.",
  deposits:
    "Each bank deposit needs a unique ID and processor batch reference.",
  accounts: "Use signed balances and yes or no for active status.",
  entries: "Use one positive side per journal line, within the review month.",
  examples: "Cite a prior reference and an approved account.",
  requests:
    "Enter the original memo and currency. A suggestion needs three supported accounts.",
  amounts:
    "Use PKR per currency unit or a dash if unknown. Quote values containing commas.",
  scans: "Use a confidence from 0 to 100. Corrections need a reviewer alias.",
};
function Downloads({
  source,
  tab,
  download,
}: {
  source: Input;
  tab: string;
  download: Download;
}) {
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState(false);
  const pending = useRef<AbortController | null>(null);
  useEffect(() => () => pending.current?.abort(), []);
  async function start(kind: "pdf" | "xlsx") {
    if (pending.current) return;
    const request = new AbortController();
    pending.current = request;
    setBusy(true);
    setFailed(false);
    try {
      await download(source, tab, kind, request.signal);
    } catch {
      if (!request.signal.aborted) setFailed(true);
    } finally {
      pending.current = null;
      if (!request.signal.aborted) setBusy(false);
    }
  }
  return (
    <div className="stack">
      <div className={styles.claims}>
        <button
          className="button button-secondary"
          disabled={busy}
          onClick={() => start("pdf")}
        >
          Download PDF
        </button>
        <button
          className="button button-secondary"
          disabled={busy}
          onClick={() => start("xlsx")}
        >
          Download Excel
        </button>
      </div>
      <small>
        Downloads include all rows in {labels[tab]}, even when filtered.
      </small>
      {busy ? <p role="status">Preparing report…</p> : null}
      {failed ? (
        <p role="alert" className="field-error">
          Report unavailable. Check your access or try again.
        </p>
      ) : null}
    </div>
  );
}

function searchable(value: string) {
  return value
    .replace(/[\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]/g, "")
    .replace(
      /([0-9۰-۹٠-٩０-９])[\u00a0\u2009\u202f](?=[0-9۰-۹٠-٩０-９]{3}(?![0-9۰-۹٠-٩０-９]))/g,
      "$1",
    )
    .normalize("NFKC")
    .toLowerCase()
    .replace(/[۰-۹٠-٩]/g, (digit) => String(digit.charCodeAt(0) & 15))
    .replace(/٫/g, ".")
    .replace(/(\d)[٬,](?=\d)/g, "$1");
}

const PAGE_SIZE = 50;
function Report({
  reports,
  source,
  download,
}: {
  reports: Packet["reports"];
  source: Input;
  download?: Download;
}) {
  const [tab, setTab] = useState("summary");
  const [held, setHeld] = useState(false);
  const [currency, setCurrency] = useState("");
  const [search, setSearch] = useState("");
  const find = useRef<HTMLInputElement>(null);
  const [offset, setOffset] = useState(0);
  const results = useRef<HTMLDivElement>(null);
  const query = searchable(search.trim());
  const all = useMemo(() => reports[tab] ?? [], [reports, tab]);
  const currencies = useMemo(
    () => Array.from(new Set(all.map((r) => r.Currency))).filter(Boolean),
    [all],
  );
  const rows = useMemo(
    () =>
      all.filter(
        (row) =>
          (!held || row.Status === "Hold") &&
          (!currency || currency === row.Currency) &&
          (!query ||
            Object.values(row).some((v) => searchable(v).includes(query))),
      ),
    [all, held, currency, query],
  );
  const hiddenHolds = useMemo(() => {
    const count = (items: typeof all) =>
      items.filter((item) => item.Status === "Hold").length;
    return tab === "summary" ? 0 : count(all) - count(rows);
  }, [all, rows, tab]);
  const holdControl = useRef<HTMLInputElement>(null);
  const pageRows = rows.slice(offset, offset + PAGE_SIZE);
  const holdsElsewhere =
    tab === "summary"
      ? 0
      : rows.reduce(
          (count, row, index) =>
            count +
            Number(
              row.Status === "Hold" &&
                (index < offset || index >= offset + PAGE_SIZE),
            ),
          0,
        );
  const nextHold = rows.findIndex(
    (row, index) => row.Status === "Hold" && index >= offset + PAGE_SIZE,
  );
  const firstHold = rows.findIndex((row) => row.Status === "Hold");
  function changePage(next: number) {
    setOffset(next);
    if (results.current) {
      results.current.scrollLeft = 0;
      results.current.scrollTop = 0;
      results.current.focus();
    }
  }
  const columns = Object.keys(all[0] ?? {});
  return (
    <section className="card stack" aria-label="Accounting reports">
      <div className={styles.claims} role="group" aria-label="Choose report">
        {Object.keys(reports).map((k) => (
          <button
            key={k}
            type="button"
            aria-pressed={tab === k}
            className={tab === k ? "button" : "button button-secondary"}
            onClick={() => {
              setOffset(0);
              setTab(k);
              setHeld(false);
              setCurrency("");
              setSearch("");
            }}
          >
            {labels[k]}
          </button>
        ))}
      </div>
      <h3>{labels[tab]}</h3>
      <p>{descriptions[tab]}</p>
      {download && all.length ? (
        <Downloads key={tab} tab={tab} source={source} download={download} />
      ) : null}
      {tab === "summary" ? (
        <div className={styles.metrics}>
          {pageRows.map((row) => (
            <article key={row.Currency} className={styles.line}>
              <h4>{row.Currency}</h4>
              <strong>{row["Held rows"] ?? "0"} held rows</strong>
              <span>Overdue · {row.Overdue ?? "—"}</span>
              <span>Unapplied · {row.Unapplied ?? "—"}</span>
            </article>
          ))}
        </div>
      ) : null}
      {tab === "signals" && rows.length ? (
        <p className={styles.line}>
          <strong>
            {rows.filter((row) => row.Status === "Hold").length} holds in view
          </strong>
          <span>
            Compare each reference with the original invoice or bank entry.
          </span>
        </p>
      ) : null}
      {tab === "aging" && rows.length ? (
        <div className={styles.metrics}>
          {pageRows.slice(0, 3).map((row) => (
            <article
              key={JSON.stringify([row.Customer, row.Currency])}
              className={styles.line}
            >
              <h4>
                {row.Customer} · {row.Currency}
              </h4>
              <strong>Over 90 days · {row["91+"]}</strong>
              <span>On hold · {row["On hold"]}</span>
            </article>
          ))}
        </div>
      ) : null}
      <div className={styles.claims}>
        <label className="field">
          Find a row
          <input
            ref={find}
            dir="auto"
            type="search"
            value={search}
            onKeyDown={(e) => {
              if (e.key === "Escape" && search && !e.nativeEvent.isComposing) {
                e.preventDefault();
                setSearch("");
                setOffset(0);
              }
            }}
            onChange={(e) => {
              setOffset(0);
              setSearch(e.target.value);
            }}
          />
        </label>
        <label className="field">
          Currency
          <select
            value={currency}
            onChange={(e) => {
              setOffset(0);
              setCurrency(e.target.value);
            }}
          >
            <option value="">All currencies</option>
            {currencies.map((c) => (
              <option key={c}>{c}</option>
            ))}
          </select>
        </label>
        {tab !== "summary" ? (
          <label>
            <input
              type="checkbox"
              ref={holdControl}
              checked={held}
              onChange={(e) => {
                setOffset(0);
                setHeld(e.target.checked);
              }}
            />{" "}
            Holds only
          </label>
        ) : null}
        <button
          type="button"
          className="button button-secondary"
          disabled={!held && !currency && !search}
          onClick={() => {
            setHeld(false);
            setCurrency("");
            setSearch("");
            setOffset(0);
            find.current?.focus();
          }}
        >
          Clear filters
        </button>
      </div>
      <p role="status" aria-atomic="true">
        {rows.length} of {all.length} rows
        {rows.length > PAGE_SIZE
          ? ` · Showing ${offset + 1}–${offset + pageRows.length}`
          : null}
        {holdsElsewhere > 0
          ? ` · ${holdsElsewhere} ${holdsElsewhere === 1 ? "hold" : "holds"} on other pages`
          : null}
        {hiddenHolds > 0
          ? ` · ${hiddenHolds} ${hiddenHolds === 1 ? "hold" : "holds"} hidden by filters`
          : null}
      </p>
      {hiddenHolds > 0 ? (
        <div>
          <button
            type="button"
            className="button button-secondary"
            onClick={() => {
              setSearch("");
              setCurrency("");
              setHeld(true);
              setOffset(0);
              holdControl.current?.focus();
            }}
          >
            Show all holds
          </button>
        </div>
      ) : null}
      {rows.length > PAGE_SIZE ? (
        <nav className={styles.claims} aria-label="Report pages">
          {holdsElsewhere > 0 ? (
            <button
              type="button"
              className="button button-secondary"
              onClick={() =>
                changePage(
                  Math.floor(
                    (nextHold < 0 ? firstHold : nextHold) / PAGE_SIZE,
                  ) * PAGE_SIZE,
                )
              }
            >
              {nextHold === firstHold || nextHold < 0
                ? "Go to first hold"
                : "Go to next hold"}
            </button>
          ) : null}
          <button
            type="button"
            className="button button-secondary"
            disabled={offset === 0}
            onClick={() => changePage(offset - PAGE_SIZE)}
          >
            Previous rows
          </button>
          <button
            type="button"
            className="button button-secondary"
            disabled={offset + PAGE_SIZE >= rows.length}
            onClick={() => changePage(offset + PAGE_SIZE)}
          >
            Next rows
          </button>
        </nav>
      ) : null}
      {rows.length ? (
        <div
          ref={results}
          className={styles.report}
          role="region"
          aria-label={labels[tab] + " results"}
          tabIndex={0}
        >
          <table>
            <caption>{labels[tab]} · synthetic preview</caption>
            <thead>
              <tr>
                {columns.map((k) => (
                  <th scope="col" key={k}>
                    {k}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {pageRows.map((r, i) => (
                <tr key={i + offset}>
                  {columns.map((k) => (
                    <td key={k}>
                      {k === "Status" && r[k] === "Hold" ? (
                        <strong className={styles.hold}>Hold</strong>
                      ) : (
                        <bdi
                          dir="auto"
                          lang={
                            k === "Label" &&
                            /[\u0620-\u064a\u0671-\u06d3]/.test(r[k])
                              ? "ur"
                              : undefined
                          }
                        >
                          {r[k]}
                        </bdi>
                      )}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <p>
          {all.length
            ? "No rows match these filters."
            : "No source rows for this report."}
        </p>
      )}
    </section>
  );
}

export default function Accounting({
  load,
  download,
}: {
  load: Load;
  download?: Download;
}) {
  const [data, setData] = useState<Input>();
  const [reports, setReports] = useState<Packet["reports"]>();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(true);
  const [attempt, setAttempt] = useState(0);
  const [sheet, setSheet] = useState("sales");
  useEffect(() => {
    let active = true;
    load()
      .then((packet) => {
        if (!active) return;
        setData({ as_of: packet.as_of, files: packet.files });
        setReports(packet.reports);
      })
      .catch(() => {
        if (active) setError("Could not load the synthetic sample.");
      })
      .finally(() => {
        if (active) setBusy(false);
      });
    return () => {
      active = false;
    };
  }, [load, attempt]);
  function edit(input: Input) {
    setData(input);
    setReports(undefined);
    setError("");
  }
  async function calculate() {
    if (!data || busy) return;
    setBusy(true);
    setReports(undefined);
    setError("");
    try {
      const updated = await load(data);
      setReports(updated.reports);
    } catch (e) {
      if (e instanceof ApiError && [401, 403, 404].includes(e.status)) {
        setData(undefined);
        setError("Access unavailable. Check your workspace.");
      } else
        setError(
          e instanceof ApiError && e.status === 422
            ? e.message
            : "Could not check the export. Review the files and retry.",
        );
    } finally {
      setBusy(false);
    }
  }
  return (
    <section className="stack" aria-label="Accounting review">
      <div className={styles.bar}>
        <h2>Accounting review</h2>
        <p>Read-only · Synthetic records only</p>
      </div>
      {data ? (
        <>
          <details className="card stack">
            <summary>Review CSV inputs</summary>
            <p>
              Use a single company snapshot. Keep the headers. Use a dash for
              missing optional values. Changes clear the previous report.
            </p>
            <fieldset disabled={busy} className={styles.form}>
              <legend>Input files</legend>
              <label className="field">
                Review date
                <input
                  type="date"
                  value={data.as_of}
                  onChange={(e) => edit({ ...data, as_of: e.target.value })}
                />
              </label>
              <label className="field">
                Source
                <select
                  value={sheet}
                  onChange={(e) => setSheet(e.target.value)}
                >
                  {Object.keys(data.files).map((k) => (
                    <option key={k} value={k}>
                      {names[k]}
                    </option>
                  ))}
                </select>
              </label>
              <label className="field">
                {names[sheet]} CSV
                <textarea
                  spellCheck={false}
                  rows={6}
                  value={data.files[sheet]}
                  onChange={(e) =>
                    edit({
                      ...data,
                      files: { ...data.files, [sheet]: e.target.value },
                    })
                  }
                />
              </label>
              <p>{advice[sheet]}</p>
              <small>
                {sheet === "payments"
                  ? "For an explicit split, enter invoice IDs and portions such as D:3500+E:1000. The portions must equal the transfer. "
                  : null}
                Paste UTF-8 CSV text. Up to 200 rows per source. Use fictional
                references and amounts.
              </small>
            </fieldset>
          </details>
          <div className={styles.bar}>
            <p>
              Through {data.as_of || "unknown"} ·{" "}
              {reports ? "Preview ready" : "Recalculate to see results"}
            </p>
            <button
              className="button"
              disabled={!data.as_of || busy}
              onClick={calculate}
            >
              Recalculate
            </button>
          </div>
        </>
      ) : null}
      {busy ? <p role="status">Checking synthetic records…</p> : null}
      {error ? (
        <p role="alert" className="field-error">
          {error}
        </p>
      ) : null}
      {!busy && !data ? (
        <button
          className="button"
          onClick={() => {
            setBusy(true);
            setError("");
            setAttempt((x) => x + 1);
          }}
        >
          Retry sample
        </button>
      ) : null}
      {reports && data ? (
        <Report source={data} download={download} reports={reports} />
      ) : null}
    </section>
  );
}
