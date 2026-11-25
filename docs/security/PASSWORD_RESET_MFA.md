# Password reset + MFA (FR-18)

**Phase 4a, branch `work/final-p4a-session`. Supabase-native
recovery for all users; authenticator-based MFA required for
approvers/administrators, optional for clerks.**

## Password reset (Supabase-native)

| Step | How |
|---|---|
| Request | `POST /api/auth/reset-request` → `resetPasswordForEmail(email, { redirectTo: origin + "/reset-password" })`. The response is always `{ok: true}`, whether or not the email has an account — the endpoint cannot be used to probe for accounts. 501 in stub mode. Page: `/forgot-password`. |
| Link | Supabase emails a recovery link. It lands on `/reset-password` with the tokens in the URL hash (`#access_token=...&refresh_token=...&type=recovery`). The hash never leaves the browser except in the same-origin POST below; the page clears it from the URL on load so the tokens are not copied with it. |
| Confirm | `POST /api/auth/reset-confirm` → `setSession` + `updateUser({password})`. Password must be ≥ 8 characters. The new session lands in HttpOnly cookies. Page: `/reset-password`. |

The reset link expires (Supabase default). An expired link shows
"request a new one" — there is no way to extend a link.

## MFA (authenticator / TOTP)

| Aspect | Behaviour |
|---|---|
| Requirement | **Required** for approvers and administrators; **optional** for clerks. |
| Enforcement | Server-side, on every authenticated request: the API's `_mfa_required_for` (Supabase provider only; role approver/admin; `aal != "aal2"` → 403 `MFA_REQUIRED`). An AAL1 session cannot reach any data — the gate is not a frontend redirect. In stub mode there is no MFA (no second factor exists there). |
| Enrolment | `POST /api/auth/mfa/enroll` → TOTP factor + secret + otpauth URI; the user adds it to their authenticator app, then verifies one code (`POST /api/auth/mfa/challenge` + `POST /api/auth/mfa/verify`) to activate it. Page: `/mfa/enroll`. The secret is shown once, to that user only — never logged, never stored in the browser. |
| Verification | After sign-in, an approver/admin at AAL1 gets `{mfa_required: true, enrolled}` from the login route; the login page routes to `/mfa/verify` (or `/mfa/enroll` if no factor is enrolled yet) and the Shell redirects an MFA-pending session there. Page: `/mfa/verify`. On success the session is AAL2 and the AuthProvider refreshes. |
| Unenrolment | `POST /api/auth/mfa/unenroll` refuses to remove the **last verified factor** for an approver/admin (that would silently drop the requirement). A clerk may remove their only factor. |

## Lost device

**There is no self-service MFA recovery.** If an approver/admin
loses their authenticator device:

1. They cannot sign in (the API will keep answering 403
   `MFA_REQUIRED` — correctly).
2. Recovery is founder-only: the founder clears the factor from
   the Supabase dashboard (Auth → Users → the user → MFA factors),
   after which the user signs in at AAL1 and re-enrols from
   `/mfa/enroll`.
3. There is deliberately no "email me a bypass code" flow — a
   bypass code would be a second password, weaker than the MFA it
   replaces.

Until the founder performs step 2, the account is locked out by
design. Record the recovery in the same way as any other
founder-performed account action; do not improvise a bypass.

## Testing

Tested entirely with synthetic accounts before deployment; no
production user changes. API tests
(`apps/api/tests/integration/test_p4a_session_auth.py`) cover the
MFA gate under the Supabase provider (approver aal1 → 403,
aal2 → 200, clerk aal1 → 200, missing `aal` fails closed, admin
aal1 → 403, Supabase logout by `jti` → 401 before the MFA gate).
The web MFA pages are exercised by the E2E suite in stub mode
only in the sense that the routes exist and render — the TOTP
flow itself needs a Supabase project and is founder-verified on
deployment, not by this branch.
