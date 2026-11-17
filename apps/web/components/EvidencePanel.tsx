"use client";

import { formatMoney } from "../lib/api";
import { Tabs } from "./Tabs";

/** Evidence panel for one exception (DESIGN.md §5): tabs for the PO,
 *  GRN and Contract evidence. The mismatch row is highlighted and the
 *  values are shown as text, not only as colour. The evidence object
 *  shape comes from the match engine (contract §3); unknown keys are
 *  rendered generically so new evidence fields still display. */

const TAB_KEYS = ["po", "grn", "contract"] as const;
type TabKey = (typeof TAB_KEYS)[number];

const TAB_LABELS: Record<TabKey, string> = {
  po: "Purchase order",
  grn: "Goods receipt",
  contract: "Contract",
};

/** Evidence keys that belong to each tab; anything else goes to PO. */
function tabForKey(key: string): TabKey {
  if (key.includes("contract") || key.includes("clause")) return "contract";
  if (key.includes("grn") || key.includes("received") || key.includes("qty_received")) return "grn";
  return "po";
}

function prettyKey(key: string): string {
  return key.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
}

function prettyValue(value: unknown): string {
  if (value === null || value === undefined) return "—";
  if (typeof value === "object") return JSON.stringify(value);
  return String(value);
}

/** Duplicate candidates are {id, invoice_number, invoice_date, total}
 *  rows from the match engine — render them as a readable list, not a
 *  raw JSON blob. */
function isCandidateList(value: unknown): value is Array<Record<string, unknown>> {
  return (
    Array.isArray(value) &&
    value.length > 0 &&
    value.every((item) => typeof item === "object" && item !== null && "invoice_number" in item)
  );
}

/** Keys whose values are amounts to highlight as the mismatch. */
const MISMATCH_KEYS = new Set([
  "invoice_unit_price",
  "contract_price",
  "po_unit_price",
  "invoice_qty",
  "qty_received",
  "invoice_total",
  "expected_total",
  "invoice_tax",
  "expected_tax",
]);

export function EvidencePanel({
  evidence,
  currency,
}: {
  evidence: Record<string, unknown>;
  currency?: string | null;
}) {
  const entries = Object.entries(evidence ?? {});
  const tabs = TAB_KEYS.filter(
    (key) => key === "po" || entries.some(([k]) => tabForKey(k) === key),
  ).map((key) => ({ id: key, label: TAB_LABELS[key] }));

  return (
    // A plain div, not a nested <section>: the parent page already
    // provides the labelled Evidence section.
    <Tabs tabs={tabs} label="Evidence source">
      {(activeId) => {
        const tab = activeId as TabKey;
        const visible = entries.filter(([key]) => tabForKey(key) === tab);
        return visible.length === 0 ? (
          <p className="muted">
            No {TAB_LABELS[tab].toLowerCase()} evidence recorded for this exception.
          </p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th scope="col">Field</th>
                  <th scope="col">Value</th>
                </tr>
              </thead>
              <tbody>
                {visible.map(([key, value]) => (
                  <tr key={key} className={MISMATCH_KEYS.has(key) ? "evidence-mismatch" : undefined}>
                    <td>{prettyKey(key)}</td>
                    <td className="amount">
                      {isCandidateList(value) ? (
                        <ul style={{ margin: 0, paddingLeft: 16 }}>
                          {value.map((candidate) => (
                            <li key={String(candidate.id ?? candidate.invoice_number)}>
                              {String(candidate.invoice_number)}
                              {candidate.invoice_date ? ` · ${String(candidate.invoice_date)}` : ""}
                              {candidate.total !== undefined && candidate.total !== null &&
                              (typeof candidate.total === "string" || typeof candidate.total === "number")
                                ? ` · ${formatMoney(candidate.total, currency)}`
                                : ""}
                            </li>
                          ))}
                        </ul>
                      ) : key.includes("price") || key.includes("amount") || key.includes("total") || key.includes("tax")
                        ? formatMoney(typeof value === "string" || typeof value === "number" ? value : null, currency)
                        : prettyValue(value)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        );
      }}
    </Tabs>
  );
}
