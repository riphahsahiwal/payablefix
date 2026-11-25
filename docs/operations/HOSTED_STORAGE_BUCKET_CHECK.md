# Hosted Storage bucket privacy check (B-03)

**Read-only probe. No sign-in, no tokens, no data changed.**

## Probe (2026-11-25 ~04:10 PKT, by the Phase 4a agent)

Target: Supabase project `aizmwpvdherbyuznpzur`, bucket
`invoice-originals` (the config default). The anon key used was
the **public publishable key** extracted from the live site's own
public JavaScript (`/_next/static/chunks/607-f3ff1f0b08e92a19.js`
on `https://payablefix.netlify.app`, which embeds
`https://aizmwpvdherbyuznpzur.supabase.co` and the `sb_publishable_…`
key). Publishable keys are designed to be public; the key value is
not recorded here.

| Probe | Result |
|---|---|
| `GET /storage/v1/bucket/invoice-originals` (anon key) | 400 `{"statusCode":"404","error":"Bucket not found","code":"NoSuchBucket"}` — the bucket's metadata is not visible to anon. |
| `GET /storage/v1/bucket` (anon key) | 200 `[]` — no bucket is visible to anon. |
| `POST /storage/v1/object/list/invoice-originals` `{"prefix":""}` (anon key) | 200 `[]` — no object is visible to anon. |
| `POST /storage/v1/object/list/invoice-originals` `{"prefix":"invoices/"}` (anon key) | 200 `[]` — no object is visible to anon under a nested prefix either. |
| Same list call with **no auth headers at all** | 400 `headers must have required property 'authorization'` — the endpoint requires auth headers. |

## Verdict

**PASS (no leak).** An unauthenticated caller using only the
public publishable key can enumerate **no bucket, no object name,
no file content, and no metadata** for `invoice-originals`.

## Honest ambiguity

The anon-side evidence cannot distinguish "the bucket exists and
RLS hides everything from anon" from "the bucket does not exist on
the hosted project". The object-list endpoint answered 200 with an
empty array rather than a bucket error, which is consistent with
the bucket existing behind RLS — but that is an inference, not a
proof. Either way the privacy outcome is the same (nothing leaks);
the distinction matters only for the storage-configuration record,
and it needs the service-role key (founder-held, never used by this
probe) to settle. Do not claim the bucket "exists" on this evidence
alone.

## Side observation (not part of B-03)

The live site's JavaScript still contains the **pre-Phase-4a**
client auth flow (browser Supabase client mirroring the access
token into a JS-readable `ap_token` cookie). The hosted deployment
is the old build; Phase 4a is branch-only and undeployed. That is
expected — this probe measured the current hosted state, not the
branch.
