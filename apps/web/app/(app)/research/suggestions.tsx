import { useState } from "react";
const steps = [
  [
    "DUPLICATE",
    "Duplicate review",
    "AP supervisor",
    "Compare the earlier bill and supplier number before requesting another invoice.",
  ],
  [
    "INCOMPLETE",
    "Missing records",
    "ERP administrator",
    "Confirm the export cutoff and obtain missing receipt pages.",
  ],
  [
    "UNIT",
    "Unit check",
    "Purchasing",
    "Verify the order and invoice units without assuming a conversion.",
  ],
  [
    "RECEIPT_REVIEW",
    "Receipt balance",
    "Warehouse",
    "Check returns, reversals and allocations against the receipt ledger.",
  ],
  [
    "OPEN_CREDIT",
    "Credit review",
    "AP supervisor",
    "Request the linked credit note and its application record.",
  ],
  [
    "QUANTITY",
    "Receipt reference",
    "Warehouse",
    "Request the signed receipt for the missing units.",
  ],
  [
    "PRICE",
    "Price review",
    "Purchasing",
    "Compare the agreed unit rate with the supplier invoice.",
  ],
] as const;

export type Scenario = {
  units: { line: string; qty: string; unit: string }[];
  removed: string[];
  remaining: string[];
  quantity_gap: string;
  price_delta: string;
};
export default function Suggestions({
  scenario,
  refs,
  flags,
  version,
  draft,
}: {
  scenario?: Scenario | null;
  refs?: string[];
  flags: string[];
  version: number;
  draft: (message: string) => void;
}) {
  const [preview, setPreview] = useState(false);
  const choices = steps.filter(([key]) => flags.includes(key));
  if (!choices.length || choices.length !== flags.length)
    return <p>No reliable suggestion. Review the source rows.</p>;
  return (
    <section className="stack" aria-label="Next evidence">
      <h3>Next evidence</h3>
      {refs?.length ? <p>Source references · {refs.join(", ")}</p> : null}
      <p>
        Requests appear in priority order. Each hold needs its own evidence.
        Choose a rating to draft a note for review.
      </p>
      <ol className="stack">
        {choices.map(([key, title, owner, reason]) => (
          <li key={key}>
            <strong>{title}</strong> · {owner}
            <p>{reason}</p>
            <div role="group" aria-label={title + " feedback"}>
              {["Helpful", "Not helpful", "Unsure"].map((label) => (
                <button
                  className="button button-secondary"
                  key={label}
                  type="button"
                  aria-label={label + " for " + title}
                  onClick={() =>
                    draft(
                      "v" + version + " " + key + " · " + label.toLowerCase(),
                    )
                  }
                >
                  {label}
                </button>
              ))}
            </div>
          </li>
        ))}
      </ol>
      {flags.includes("QUANTITY") ? (
        <>
          <button
            type="button"
            className="button button-secondary"
            aria-expanded={preview}
            onClick={() => setPreview(!preview)}
          >
            {preview ? "Close preview" : "Preview receipt reference"}
          </button>
          {preview ? (
            <p role="status">
              If the warehouse supplies a reference alone, the units still need
              verification. No amounts change. Remaining checks include{" "}
              {choices.map((x) => x[1]).join(", ")}. Nothing was saved or sent.
              {scenario ? (
                <span>
                  {" "}
                  If the warehouse confirms{" "}
                  {scenario.units
                    .map((u) => u.qty + " " + u.unit + " on " + u.line)
                    .join(", ")}{" "}
                  for version {version}, the projected quantity gap is PKR{" "}
                  {scenario.quantity_gap} and the price difference is PKR{" "}
                  {scenario.price_delta}. Checks removed in this preview ·{" "}
                  {scenario.removed.join(", ")}. Remaining holds ·{" "}
                  {scenario.remaining.join(", ") || "none"}. Payment stays
                  disabled.
                </span>
              ) : (
                <span>
                  {" "}
                  A quantity projection needs verified units and sufficient
                  order capacity.
                </span>
              )}
            </p>
          ) : null}
        </>
      ) : null}
    </section>
  );
}
