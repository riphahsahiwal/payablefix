/** Use the same retention statement before and after invite redemption. */
export const trialRetention =
  "Trial data is kept for 30 days after expiry, then becomes eligible for administrator cleanup.";

export function TrialNotice() {
  return (
    <div className="trial-notice">
      <section
        id="evaluation-terms"
        tabIndex={-1}
        aria-labelledby="terms-heading"
      >
        <h2 id="terms-heading">Evaluation terms</h2>
        <p>
          Only invited participants may use this 14-day evaluation. Use
          synthetic invoices only. Keep your invite and account private. Do not
          upload real financial records, connect a live ERP or use the results
          to pay a supplier.
        </p>
      </section>
      <section
        id="evaluation-privacy"
        tabIndex={-1}
        aria-labelledby="privacy-heading"
      >
        <h2 id="privacy-heading">Privacy notice</h2>
        <p>
          PayableFix uses your work email and optional name for your account.
          The workspace records activity for audit. Program administrators can
          read optional feedback. Leave personal data out of feedback and sample
          files.
        </p>
        <p>
          An administrator performs cleanup after the retention period above.
          For access, correction or deletion requests, contact the person who
          invited you.
        </p>
      </section>
      <a href="#redeem-code">Back to invite code</a>
    </div>
  );
}
