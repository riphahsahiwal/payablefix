import { useEffect, useState } from "react";
import { ApiError } from "../../../lib/api";
import styles from "./research.module.css";

type Sheet = Record<string, string>;
type Input = { as_of: string; files: Sheet };
export type Packet = Input & { reports: Record<string, Sheet[]> };
type Load = (body?: Input) => Promise<Packet>;
const labels: Sheet = {
  summary: "Overview",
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

function Report({ reports }: { reports: Packet["reports"] }) {
  const [tab, setTab] = useState("summary");
  const [held, setHeld] = useState(false);
  const [currency, setCurrency] = useState("");
  const [search, setSearch] = useState("");
  const all = reports[tab] ?? [];
  const currencies = Array.from(new Set(all.map((r) => r.Currency)));
  const rows = all.filter(
    (row) =>
      (!held || row.Status === "Hold") &&
      (!currency || currency === row.Currency) &&
      Object.values(row).some((v) =>
        v.toLowerCase().includes(search.trim().toLowerCase()),
      ),
  );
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
      <div className={styles.claims}>
        <label className="field">
          Find a row
          <input
            type="search"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </label>
        <label className="field">
          Currency
          <select
            value={currency}
            onChange={(e) => setCurrency(e.target.value)}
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
              checked={held}
              onChange={(e) => setHeld(e.target.checked)}
            />{" "}
            Holds only
          </label>
        ) : null}
      </div>
      <p role="status">
        {rows.length} of {all.length} rows
      </p>
      {rows.length ? (
        <div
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
              {rows.map((r, i) => (
                <tr key={i}>
                  {columns.map((k) => (
                    <td key={k}>
                      {k === "Status" && r[k] === "Hold" ? (
                        <strong className={styles.hold}>Hold</strong>
                      ) : (
                        <bdi>{r[k]}</bdi>
                      )}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <p>No rows match these filters.</p>
      )}
    </section>
  );
}

export default function Accounting({ load }: { load: Load }) {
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
              <small>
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
      {reports ? <Report reports={reports} /> : null}
    </section>
  );
}
