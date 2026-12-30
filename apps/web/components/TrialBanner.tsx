"use client";

import type { Membership } from "../lib/types";
import { trialRetention } from "./TrialNotice";

/** Trial banner (Task 7 — evaluation experience).
 *
 * Rendered by the Shell on every app page when the active membership
 * is a trial tenant. Display-only: expiry is enforced server-side
 * (get_context + login); this banner only states what the server
 * reports. The copy is the evaluation notice from the design doc
 * §2.7, verbatim. */
export function TrialBanner({ membership }: { membership: Membership | undefined }) {
  if (!membership?.is_trial) return null;
  const expires = membership.trial_expires_at
    ? new Date(membership.trial_expires_at).toLocaleDateString(undefined, {
        year: "numeric",
        month: "long",
        day: "numeric",
      })
    : null;
  return (
    <div className="trial-banner" role="note">
      <div>
        <strong>Evaluation only</strong>
        <span>
          Use synthetic data only. Real financial records and live ERP connections are NOT
          supported.
        </span>
      </div>
      <details>
        <summary>Trial details</summary>
        {expires ? (
          <>
            This evaluation expires on{" "}
            <time dateTime={membership.trial_expires_at ?? undefined}>{expires}</time>.{" "}
          </>
        ) : null}
        {trialRetention}
      </details>
    </div>
  );
}
