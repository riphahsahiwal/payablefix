"use client";

import { useQuery } from "@tanstack/react-query";
import { useCallback, useRef, useState } from "react";
import {
  ApiError,
  apiFetch,
  formatMoney,
  newIdempotencyKey,
} from "../../../lib/api";
import { useAuth } from "../../../lib/auth";
import { activeMembership } from "../../../lib/membership";
import Suggestions, { type Scenario } from "./suggestions";
import Accounting, { type Packet } from "./accounting";
import styles from "./research.module.css";

const headers = {
  orders: "line,vendor,unit,currency,qty,rate,used",
  invoices: "case,document,vendor,number,line,unit,currency,qty,rate,credit",
  receipts: "event,line,unit,qty",
  history: "document,vendor,number",
  allocations: "allocation,event,qty",
};
const files = Object.keys(headers) as Array<keyof typeof headers>;
const names: Record<string, string> = {
  orders: "Purchase orders",
  invoices: "Supplier invoices",
  receipts: "Delivery receipts",
  history: "Prior bills",
  allocations: "Prior allocations",
};
const sample = {
  orders: headers.orders + "\nLOT9-1,S9,EA,PKR,100,1000,0",
  invoices: headers.invoices + "\nC009,BILL9,S9,009,LOT9-1,EA,PKR,100,1000,",
  receipts: headers.receipts + "\nIN9,LOT9-1,EA,80",
  history: headers.history + "\nOLDER9,S9,009",
};
const reasons: Record<string, string> = {
  DUPLICATE: "Duplicate invoice",
  QUANTITY: "Quantity gap",
  PRICE: "Price difference",
  UNIT: "Check units",
  RECEIPT_REVIEW: "Verify receipt balance",
  INCOMPLETE: "Incomplete evidence",
  OPEN_CREDIT: "Open credit",
};
const noteKinds: Record<string, string> = {
  evidence_requested: "Evidence requested",
  disputed: "Disputed",
  reviewed: "Reviewed",
};
type Row = Record<string, string>;
type Check = {
  digest: string;
  as_of: string;
  company: string;
  cases: number;
  complete: boolean;
  mapping: Row;
  rows: Record<string, number>;
  history_rows: number;
};
type Amounts = {
  quantity_gap: string | null;
  price_delta: string | null;
  flags: string[];
};
type Entry = Amounts & {
  id: string;
  version: number;
  case_ref: string;
  as_of?: string;
  complete?: boolean;
};
type Line = Amounts & {
  line: string;
  received: string;
  prior: string;
  covered: string | null;
  short: string | null;
};
type Revision = Entry & {
  hypothetical?: Scenario | null;
  source: { complete: boolean; as_of: string } & Record<
    keyof typeof headers,
    Row[]
  >;
  rule: string;
  snapshot: string;
  at: string;
  role: string;
  lines: Line[];
  added: string[];
  removed: string[];
  note: { kind: string; message: string } | null;
};
type Receipt = Amounts & {
  digest: string;
  changed: boolean;
  version: number;
  as_of: string;
};
type Access = { company: string; admin: boolean };

function request<T>(
  company: string,
  path: string,
  body?: object,
  key?: string,
  signal?: AbortSignal,
) {
  const h = new Headers({ "X-Company-ID": company });
  if (key) h.set("Idempotency-Key", key);
  return apiFetch<T>("/research" + path, {
    headers: h,
    signal,
    method: body ? "POST" : "GET",
    body: body ? JSON.stringify(body) : undefined,
  });
}

function failure(error: unknown) {
  return error instanceof ApiError && error.status < 500
    ? error.message
    : "Could not load the latest evidence. Check the connection and retry.";
}
function money(n: string | null) {
  return n === null ? "Unknown" : formatMoney(n, "PKR");
}
function unitRate(value: string) {
  // Derived amounts use two decimal places. Preserve the original rate in each formula.
  const [whole, fraction = ""] = value.split(".");
  return fraction.length > 2
    ? "PKR " + whole.replace(/\B(?=(\d{3})+(?!\d))/g, ",") + "." + fraction
    : money(value);
}
const label = (v: string) => reasons[v] ?? v;
const utc = (minute: string) =>
  minute.length === 16 ? minute + ":00Z" : minute + "Z";
const cutoff = (iso: string) =>
  iso?.replace("T", " ").replace(/(?:Z|\+00:00)$/, " UTC");
function CutoffField({
  name,
  value,
  onChange,
}: {
  name: string;
  value: string;
  onChange: (value: string) => void;
}) {
  return (
    <label className="field">
      {name} cutoff (UTC)
      <input
        type="datetime-local"
        required
        value={value}
        onChange={(e) => onChange(e.target.value)}
      />
    </label>
  );
}

function Claims({ item }: { item: Amounts }) {
  return (
    <div className={styles.claims}>
      {item.flags.length ? (
        item.flags.map((f) => (
          <span key={f} className={styles.hold}>
            {label(f)}
          </span>
        ))
      ) : (
        <span>No line flags</span>
      )}
    </div>
  );
}

function Totals({ item }: { item: Amounts }) {
  return (
    <dl className={styles.totals}>
      <div>
        <dt>Quantity gap</dt>
        <dd>{money(item.quantity_gap)}</dd>
      </div>
      <div>
        <dt>Price difference</dt>
        <dd>{money(item.price_delta)}</dd>
      </div>
    </dl>
  );
}

// A retry of the same submitted form keeps its key even if the response was lost.
function useWrite(company: string) {
  const last = useRef<{ fingerprint: string; key: string } | null>(null);
  return function write<T>(path: string, body: object) {
    const fingerprint = JSON.stringify([path, body]);
    if (!last.current || last.current.fingerprint !== fingerprint)
      last.current = { fingerprint, key: newIdempotencyKey() };
    return request<T>(company, path, body, last.current.key);
  };
}

function ImportPanel({
  access,
  open,
}: {
  access: Access;
  open: (id: string) => void;
}) {
  const [selected, setSelected] = useState<
    Partial<Record<keyof typeof headers, File>>
  >({});
  const [example, setExample] = useState(false);
  const [complete, setComplete] = useState(false);
  const [asOf, setAsOf] = useState("");
  const [preview, setPreview] = useState<{
    check: Check;
    body: { files: Row; complete: boolean; as_of: string };
  }>();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const write = useWrite(access.company);
  async function check() {
    setBusy(true);
    setError("");
    setPreview(undefined);
    try {
      const exportFiles: Row = {};
      if (example) Object.assign(exportFiles, sample);
      else
        for (const name of files) {
          const file = selected[name];
          if (!file && name === "allocations") continue;
          if (!file || file.size > 200000) {
            setError("Choose a CSV file up to 200 KB for " + names[name] + ".");
            return;
          }
          exportFiles[name] = await file.text();
        }
      if (!asOf) {
        setError("Enter the UTC cutoff from this export.");
        return;
      }
      const body = { files: exportFiles, complete, as_of: utc(asOf) };
      const check = await request<Check>(
        access.company,
        "/batches/check",
        body,
      );
      setPreview({ check, body });
    } catch (err) {
      setError(failure(err));
    } finally {
      setBusy(false);
    }
  }
  async function publish() {
    if (!preview) return;
    setBusy(true);
    setError("");
    try {
      const batch = await write<{ cases: string[] }>("/batches", {
        ...preview.body,
        digest: preview.check.digest,
      });
      open(batch.cases[0]);
    } catch (err) {
      setError(failure(err));
    } finally {
      setBusy(false);
    }
  }
  return (
    <section className="card stack" aria-labelledby="import-title">
      <h2 id="import-title">Check a synthetic export</h2>
      <p>
        Use one company, PKR and exact units. Every file needs the indicated
        header. Use only generated records.
      </p>
      <fieldset className={styles.form} disabled={busy}>
        <button
          type="button"
          className="button button-secondary"
          onClick={() => {
            setExample(!example);
            setComplete(!example);
            setAsOf(example ? "" : "2026-12-11T02:00");
            setPreview(undefined);
            setSelected({});
            setError("");
          }}
        >
          {example ? "Choose my CSV files" : "Load synthetic example"}
        </button>
        {example ? (
          <p>
            Example C009 · 100 units billed, 80 received. Another bill has the
            same supplier reference.
          </p>
        ) : (
          files.map((n) => (
            <div key={n} className="field">
              <label htmlFor={"source-" + n}>
                {names[n]}
                {n === "allocations" ? " (optional)" : ""}
              </label>
              <code>{headers[n]}</code>
              <input
                id={"source-" + n}
                type="file"
                accept=".csv,text/csv"
                onChange={(e) => {
                  setSelected({ ...selected, [n]: e.target.files?.[0] });
                  setPreview(undefined);
                  setError("");
                }}
              />
            </div>
          ))
        )}
        <CutoffField
          name="Export"
          value={asOf}
          onChange={(value) => {
            setAsOf(value);
            setPreview(undefined);
          }}
        />
        <label>
          <input
            type="checkbox"
            checked={complete}
            onChange={(e) => {
              setComplete(e.target.checked);
              setPreview(undefined);
            }}
          />{" "}
          Receipt export is complete at the cutoff
        </label>
        {!complete ? (
          <p className="muted">
            Incomplete evidence keeps the case on hold. Amounts remain unknown.
          </p>
        ) : null}
        <button className="button" onClick={check}>
          Check export
        </button>
      </fieldset>
      {preview ? (
        <div className="stack">
          <h3>Review import</h3>
          <p>
            {preview.check.cases} cases · PKR · Company {preview.check.company}
          </p>
          <p>Evidence through {cutoff(preview.check.as_of)}</p>
          {Object.entries(preview.check.mapping).map(([name, columns]) => (
            <div key={name}>
              <strong>
                {names[name]} ·{" "}
                {name === "history"
                  ? preview.check.history_rows
                  : preview.check.rows[name]}{" "}
                rows
              </strong>
              <div>
                <code>{columns}</code>
              </div>
            </div>
          ))}
          {access.admin ? (
            <button disabled={busy} className="button" onClick={publish}>
              Publish batch
            </button>
          ) : (
            <p>An administrator publishes checked batches.</p>
          )}
        </div>
      ) : null}
      {busy ? <p role="status">Checking the batch…</p> : null}
      {error ? (
        <p role="alert" className="field-error">
          {error}
        </p>
      ) : null}
    </section>
  );
}

function Queue({
  access,
  open,
}: {
  access: Access;
  open: (id: string) => void;
}) {
  const [cursor, setCursor] = useState("");
  const [filter, setFilter] = useState("");
  const { data, isPending, error, refetch } = useQuery({
    queryKey: ["research", access.company, "queue", cursor, filter],
    gcTime: 0,
    retry: false,
    queryFn: () =>
      request<{ items: Entry[]; next_cursor: string | null }>(
        access.company,
        "/cases" +
          (cursor || filter
            ? "?" +
              new URLSearchParams({
                ...(cursor ? { cursor } : {}),
                ...(filter ? { state: filter } : {}),
              })
            : ""),
      ),
  });
  return (
    <section className="card stack" aria-label="Case queue">
      <div className={styles.bar}>
        <h2>Case queue</h2>
        <label>
          Show{" "}
          <select
            value={filter}
            onChange={(e) => {
              setFilter(e.target.value);
              setCursor("");
            }}
          >
            <option value="">All cases</option>
            <option value="hold">On hold</option>
            <option value="no_line_flag">No line flags</option>
          </select>
        </label>
      </div>
      {isPending ? (
        <p role="status">Loading cases…</p>
      ) : error ? (
        <div role="alert">
          {failure(error)}{" "}
          <button className="button" onClick={() => refetch()}>
            Retry
          </button>
        </div>
      ) : !data?.items.length ? (
        <p>No matching cases. Check your filter or import a synthetic batch.</p>
      ) : (
        data.items.map((item) => (
          <article className={styles.row} key={item.id}>
            <div>
              <strong>{item.case_ref}</strong>
              <span className="muted"> · Version {item.version}</span>
              <p>
                Through {cutoff(item.as_of ?? "")} ·{" "}
                {item.complete ? "Complete" : "Incomplete"}
              </p>
              <Claims item={item} />
            </div>
            <div>
              <span className="muted">Quantity gap</span>
              <div>{money(item.quantity_gap)}</div>
            </div>
            <button
              className="button button-secondary"
              onClick={() => open(item.id)}
            >
              Review {item.case_ref}
            </button>
          </article>
        ))
      )}
      {cursor ? (
        <button
          className="button button-secondary"
          onClick={() => setCursor("")}
        >
          First page
        </button>
      ) : null}
      {data?.next_cursor ? (
        <button className="button" onClick={() => setCursor(data.next_cursor!)}>
          Next page
        </button>
      ) : null}
    </section>
  );
}

function Evidence({ item }: { item: Revision }) {
  return (
    <>
      <div className={styles.bar}>
        <span>
          Version {item.version} · {item.rule}
        </span>
        <span>Evidence through {cutoff(item.source.as_of)}</span>
        <a href="#source-evidence">View source rows</a>
      </div>
      <Claims item={item} />
      <Totals item={item} />
      <h3>How the amounts were calculated</h3>
      {item.lines.map((line, i) => {
        const inv = item.source.invoices[i],
          order = item.source.orders[i];
        return (
          <article key={line.line} className={styles.line}>
            <strong>
              {line.line} · {inv.document}
            </strong>
            <p>
              Ordered {order.qty} {order.unit || "unknown units"} · Received{" "}
              {line.received} · Previously used {line.prior}
            </p>
            <p>
              Billed {inv.qty} {inv.unit || "unknown units"} at{" "}
              {unitRate(inv.rate)} each.
            </p>
            {line.covered === null ? (
              <p>
                Calculation paused. Check source completeness, units and receipt
                balances.
              </p>
            ) : (
              <>
                <p>
                  {line.short} unsupported × {unitRate(inv.rate)} ={" "}
                  <strong>{money(line.quantity_gap)}</strong> quantity gap
                </p>
                <p>
                  {line.covered} supported × ({unitRate(inv.rate)} −{" "}
                  {unitRate(order.rate)}) ={" "}
                  <strong>{money(line.price_delta)}</strong> price difference
                </p>
              </>
            )}
          </article>
        );
      })}
      <section
        id="source-evidence"
        tabIndex={-1}
        className="stack"
        aria-label="Source rows"
      >
        <h3>Source rows</h3>
        <p>
          Snapshot {item.snapshot} ·{" "}
          {item.source.complete
            ? "Complete receipt export"
            : "Incomplete receipt export"}
        </p>
        {files.map((k) => (
          <details key={k} className={styles.source}>
            <summary>
              {names[k]} ({item.source[k].length})
            </summary>
            {item.source[k].length ? (
              item.source[k].map((row, i) => (
                <dl className={styles.data} key={i}>
                  {Object.entries(row).map(([name, value]) => (
                    <div key={name}>
                      <dt>{name}</dt>
                      <dd>{value || "—"}</dd>
                    </div>
                  ))}
                </dl>
              ))
            ) : (
              <p>No linked rows.</p>
            )}
          </details>
        ))}
      </section>
    </>
  );
}

function CasePanel({ access, id }: { access: Access; id: string }) {
  const path = "/cases/" + id;
  const [note, setNote] = useState("");
  const [kind, setKind] = useState("evidence_requested");
  const [csv, setCsv] = useState("");
  const [asOf, setAsOf] = useState("");
  const [checked, setChecked] = useState<Receipt>();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [stale, setStale] = useState(false);
  const [minimumVersion, setMinimumVersion] = useState(0);
  const [selected, setSelected] = useState<number>();
  const write = useWrite(access.company);
  const history = useQuery({
    queryKey: ["research", access.company, id],
    queryFn: () =>
      request<{ items: Revision[] }>(access.company, path + "/history"),
    retry: false,
    refetchOnWindowFocus: false,
    refetchOnReconnect: false,
    gcTime: 0,
  });
  const entries = history.data?.items;
  const latest = entries?.at(-1);
  const item = entries?.find((x) => x.version === selected) ?? latest;
  // Refetch can resolve before the query observer renders the new revision.
  const locked =
    busy ||
    stale ||
    history.isFetching ||
    (latest?.version ?? 0) < minimumVersion;
  async function reload() {
    setBusy(true);
    setChecked(undefined);
    setSelected(undefined);
    try {
      const loaded = await history.refetch();
      if (loaded.isError) return;
      if ((loaded.data?.items.at(-1)?.version ?? 0) < minimumVersion) {
        setError("Still waiting for newer evidence. Reload the case again.");
        return;
      }
      setError("");
      setStale(false);
    } finally {
      setBusy(false);
    }
  }
  async function change(action: "note" | "check" | "apply") {
    if (!latest || locked) return;
    setBusy(true);
    setError("");
    try {
      const version = latest.version;
      if (action === "check") {
        setChecked(undefined);
        const comparison = await request<Receipt>(
          access.company,
          path + "/receipts/check",
          {
            version,
            receipts: csv,
            as_of: utc(asOf),
          },
        );
        if (comparison.version !== version) {
          setStale(true);
          setError("Evidence changed. Reload the case before continuing.");
        } else setChecked(comparison);
        return;
      }
      if (action === "note") {
        await write(path + "/notes", { version, kind, message: note.trim() });
        setNote("");
      } else if (checked?.changed && checked.version === version) {
        await write(path + "/refresh", {
          version,
          receipts: csv,
          as_of: utc(asOf),
          digest: checked.digest,
        });
        setCsv("");
        setAsOf("");
      }
      await reload();
    } catch (err) {
      if (err instanceof ApiError && err.status === 409) {
        setStale(true);
        if (action === "note") setMinimumVersion(latest.version + 1);
      }
      setError(failure(err));
    } finally {
      setBusy(false);
    }
  }
  if (history.isPending) return <p role="status">Loading evidence…</p>;
  if (history.error || !latest || !item || !entries)
    return (
      <div role="alert">
        {failure(history.error)}{" "}
        <button className="button" onClick={reload}>
          Retry
        </button>
      </div>
    );
  const past = item.version !== latest.version;
  return (
    <div className={styles.split}>
      <section className="card stack" aria-label="Evidence details">
        <div className={styles.bar}>
          <h2>Case {item.case_ref}</h2>
          <button
            className="button button-secondary"
            disabled={busy}
            onClick={reload}
          >
            Reload case
          </button>
        </div>
        {past ? (
          <p role="status">
            Historical version. Reload the case to review the latest evidence.
          </p>
        ) : null}
        {error ? (
          <p className="field-error" role="alert">
            {error}
          </p>
        ) : null}
        <Evidence item={item} />
        {past ? null : (
          <fieldset className={styles.form} disabled={locked}>
            <legend>Review only</legend>
            <Suggestions
              scenario={item.hypothetical}
              refs={Array.from(
                new Set([
                  ...item.source.invoices.map((i) => i.document),
                  ...item.source.history.map((i) => i.document),
                  ...item.source.receipts.map((r) => r.event),
                ]),
              )}
              key={item.version}
              flags={item.flags}
              version={item.version}
              draft={(message) => {
                if ((note + "\n" + message).trim().length > 500) {
                  setError("Shorten your note before adding feedback.");
                  return;
                }
                setNote(note ? note + "\n" + message : message);
                setKind("reviewed");
              }}
            />
            <label className="field">
              Note type
              <select value={kind} onChange={(e) => setKind(e.target.value)}>
                {Object.entries(noteKinds).map(([k, v]) => (
                  <option key={k} value={k}>
                    {v}
                  </option>
                ))}
              </select>
            </label>
            <label className="field">
              Review note
              <textarea
                rows={3}
                maxLength={500}
                value={note}
                onChange={(e) => setNote(e.target.value)}
              />
            </label>
            <small>
              Use synthetic references only. Saving a note cannot clear a hold.
            </small>
            <button
              className="button"
              disabled={!note.trim()}
              onClick={() => change("note")}
            >
              Save note
            </button>
          </fieldset>
        )}
      </section>
      <div className="stack">
        {access.admin && !past ? (
          <section className="card stack" aria-label="New evidence">
            <h2>New receipt</h2>
            <fieldset className={styles.form} disabled={locked}>
              <CutoffField
                name="Receipt"
                value={asOf}
                onChange={(value) => {
                  setAsOf(value);
                  setChecked(undefined);
                }}
              />
              <small>
                Use a later cutoff for new rows. To reverse a receipt, add a
                cancels column with its event ID and enter the exact negative
                quantity.
              </small>
              <label className="field">
                Receipt CSV
                <textarea
                  rows={4}
                  value={csv}
                  maxLength={200000}
                  placeholder={headers.receipts}
                  onChange={(e) => {
                    setCsv(e.target.value);
                    setChecked(undefined);
                  }}
                />
              </label>
              {item.case_ref === "C009" ? (
                <button
                  className="button button-secondary"
                  onClick={() => {
                    setAsOf(
                      new Date(Date.parse(item.source.as_of) + 86400000)
                        .toISOString()
                        .slice(0, 16),
                    );
                    setCsv(
                      headers.receipts +
                        "\nLATE9," +
                        item.lines[0].line +
                        ",EA,20",
                    );
                    setChecked(undefined);
                  }}
                >
                  Load receipt example
                </button>
              ) : null}
              <button
                className="button"
                disabled={!csv.trim() || !asOf}
                onClick={() => change("check")}
              >
                Check receipt
              </button>
              {checked ? (
                <section className="stack" aria-label="Receipt comparison">
                  <strong>
                    {checked.changed
                      ? "Proposed result · unsaved"
                      : "Already counted. No change."}
                  </strong>
                  <p>Current quantity gap {money(item.quantity_gap)}</p>
                  <p>Evidence through {cutoff(checked.as_of)}</p>
                  <Totals item={checked} />
                  <Claims item={checked} />
                  {checked.changed ? (
                    <button className="button" onClick={() => change("apply")}>
                      Apply receipt
                    </button>
                  ) : null}
                </section>
              ) : null}
            </fieldset>
          </section>
        ) : null}
        <section className="card stack" aria-label="Revision history">
          <h2>Revision history</h2>
          <ol reversed className={styles.history}>
            {[...entries].reverse().map((v) => (
              <li key={v.version}>
                <button
                  className="button button-secondary"
                  disabled={locked}
                  aria-pressed={item.version === v.version}
                  onClick={() => setSelected(v.version)}
                >
                  View version {v.version}
                </button>
                <p>
                  {v.role.replace("_", " ")} ·{" "}
                  <time dateTime={v.at}>{new Date(v.at).toLocaleString()}</time>
                </p>
                <p>Quantity gap {money(v.quantity_gap)}</p>
                <p>Source cutoff {cutoff(v.source.as_of)}</p>
                {v.added.length ? (
                  <p>Added {v.added.map(label).join(", ")}</p>
                ) : null}
                {v.removed.length ? (
                  <p>Removed {v.removed.map(label).join(", ")}</p>
                ) : null}
                {v.note ? (
                  <>
                    <strong>{noteKinds[v.note.kind]}</strong>
                    <p>{v.note.message}</p>
                  </>
                ) : null}
              </li>
            ))}
          </ol>
        </section>
      </div>
    </div>
  );
}

async function downloadReport(
  company: string,
  body: Pick<Packet, "as_of" | "files">,
  report: string,
  kind: "pdf" | "xlsx",
  signal: AbortSignal,
) {
  const result = await request<{ content: string }>(
    company,
    "/accounting/export",
    { ...body, report, kind },
    undefined,
    signal,
  );
  if (signal.aborted) return;
  const bytes = Uint8Array.from(atob(result.content), (ch) => ch.charCodeAt(0));
  const type =
    kind === "pdf"
      ? "application/pdf"
      : "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";
  const url = URL.createObjectURL(new Blob([bytes], { type }));
  const link = document.createElement("a");
  link.href = url;
  link.download =
    "PayableFix-synthetic-" + report + "-" + body.as_of + "." + kind;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 30000);
}

function Workspace({ access }: { access: Access }) {
  const [view, setView] = useState("queue");
  const loadAccounting = useCallback(
    (input?: Pick<Packet, "as_of" | "files">) =>
      request<Packet>(access.company, "/accounting", input),
    [access.company],
  );
  const heading = useRef<HTMLHeadingElement>(null);
  function open(next: string) {
    setView(next);
    heading.current?.focus();
  }
  return (
    <div className={styles.workspace} data-testid="evidence-workspace">
      <div className={styles.bar}>
        <h1 tabIndex={-1} ref={heading}>
          Evidence review
        </h1>
        {view === "queue" ? (
          <div className={styles.claims}>
            <button
              className="button button-secondary"
              onClick={() => open("accounting")}
            >
              Accounting review
            </button>
            <button className="button" onClick={() => open("import")}>
              Import CSV
            </button>
          </div>
        ) : (
          <button
            className="button button-secondary"
            onClick={() => open("queue")}
          >
            Back to queue
          </button>
        )}
      </div>
      <p className="muted">
        Synthetic workspace · Rules only · No approvals, posting or payments
      </p>
      {view === "queue" ? (
        <Queue access={access} open={open} />
      ) : view === "accounting" ? (
        <Accounting
          load={loadAccounting}
          download={(input, report, kind, signal) =>
            downloadReport(access.company, input, report, kind, signal)
          }
        />
      ) : view === "import" ? (
        <ImportPanel access={access} open={open} />
      ) : (
        <CasePanel access={access} id={view} />
      )}
    </div>
  );
}

export default function Research() {
  const { user } = useAuth();
  const membership = activeMembership(user);
  if (
    process.env.NEXT_PUBLIC_RESEARCH_ENABLED !== "true" ||
    !membership ||
    membership.is_trial ||
    !["ap_clerk", "approver", "admin"].includes(membership.role)
  )
    return <p>Evidence review unavailable for this workspace.</p>;
  return (
    <Workspace
      key={user?.id + membership.tenant_id + membership.role}
      access={{
        company: membership.tenant_id,
        admin: membership.role === "admin",
      }}
    />
  );
}
