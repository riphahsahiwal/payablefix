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

export default function Suggestions({
  flags,
  version,
  draft,
}: {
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
            </p>
          ) : null}
        </>
      ) : null}
    </section>
  );
}
