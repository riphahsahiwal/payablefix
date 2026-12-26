"""Append-only review history. No dependency on the invoice write path."""

from collections.abc import Callable
from typing import Any
from uuid import UUID, uuid4

import psycopg

from ap_invoice.db import jsonb, set_rls_context
from ap_invoice.domain.research import Invalid, Source, append_receipts, digest, evaluate
from ap_invoice.services.audit_log import write_audit

type Data = dict[str, Any]


class Problem(Exception):
    def __init__(self, status: int, message: str):
        self.status = status
        self.message = message
        super().__init__(message)


def conflict(message: str) -> Problem:
    return Problem(409, message)


class Review:
    def __init__(self, conn: psycopg.Connection[Any], tenant: UUID, actor: UUID, role: str):
        self.db = conn
        self.tenant = tenant
        self.actor = actor
        self.role = role
        set_rls_context(conn, actor)
        # Require live membership even if permissions changed after token verification.
        row = conn.execute(
            "SELECT m.role FROM public.memberships m JOIN public.tenants t ON t.id=m.tenant_id "
            "WHERE m.user_id=%s AND m.tenant_id=%s AND t.is_synthetic AND NOT t.is_trial",
            (actor, tenant),
        ).fetchone()
        if not row or row["role"] != role or role not in ("admin", "ap_clerk", "approver"):
            raise Problem(403, "Synthetic reviewer membership required.")

    def admin(self) -> None:
        if self.role != "admin":
            raise Problem(403, "Only a synthetic workspace administrator can publish evidence.")

    def command(self, key: str, request: Data, run: Callable[[], Data]) -> Data:
        # Tenant lock also serializes audit appends, competing publications and note edits.
        self.db.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", (str(self.tenant),))
        identity = (self.tenant, self.actor, digest(key))
        fingerprint = digest(request)
        replay = self.db.execute(
            "SELECT body_hash,response FROM pf_review.commands "
            "WHERE tenant_id=%s AND actor=%s AND key_hash=%s",
            identity,
        ).fetchone()
        if replay:
            if replay["body_hash"] != fingerprint:
                raise conflict("This request key already represents a different change.")
            return dict(replay["response"])
        result = run()
        self.db.execute(
            "INSERT INTO pf_review.commands(tenant_id,actor,key_hash,body_hash,response) "
            "VALUES (%s,%s,%s,%s,%s)",
            (*identity, fingerprint, jsonb(result)),
        )
        write_audit(
            self.db,
            self.tenant,
            self.actor,
            "research.command",
            "research",
            UUID(result["id"]),
            {"operation": request["action"], "response_digest": digest(result)},
        )
        return result

    def batch(self, batch_id: UUID) -> Data:
        self.admin()
        row = self.db.execute(
            "SELECT summary FROM pf_review.batches WHERE tenant_id=%s AND id=%s",
            (self.tenant, batch_id),
        ).fetchone()
        if not row:
            raise Problem(404, "Batch unavailable.")
        return dict(row["summary"])

    def _batch(self, fingerprint: str, ids: list[UUID]) -> Data:
        bid = uuid4()
        result = {
            "id": str(bid),
            "state": "published",
            "accepted": len(ids),
            "rejected": 0,
            "cases": list(map(str, ids)),
        }
        self.db.execute(
            "INSERT INTO pf_review.batches(tenant_id,id,actor,digest,summary) VALUES(%s,%s,%s,%s,%s)",
            (self.tenant, bid, self.actor, fingerprint, jsonb(result)),
        )
        write_audit(
            self.db,
            self.tenant,
            self.actor,
            "research.published",
            "research_batch",
            bid,
            {"digest": fingerprint, "case_count": len(ids)},
        )
        return result

    def _reserve(self, case_id: UUID, keys: list[str]) -> None:
        if not keys:
            return
        rows = self.db.execute(
            "INSERT INTO pf_review.sources(tenant_id,case_id,actor,source_key) "
            "SELECT %s,%s,%s,unnest(%s::text[]) ON CONFLICT DO NOTHING RETURNING source_key",
            (self.tenant, case_id, self.actor, keys),
        ).fetchall()
        if len(rows) != len(keys):
            raise conflict(
                "A source is already in use. Reload the case or correct the source identifiers."
            )

    def publish(self, cases: dict[str, Source], fingerprint: str) -> Data:
        self.admin()
        if digest(cases) != fingerprint:
            raise conflict("The inputs changed. Preview this export again.")
        previous = self.db.execute(
            "SELECT summary FROM pf_review.batches WHERE tenant_id=%s AND digest=%s",
            (self.tenant, fingerprint),
        ).fetchone()
        if previous:
            return dict(previous["summary"])
        ids = [uuid4() for _ in cases]
        result = self._batch(fingerprint, ids)
        for case_id, (ref, source) in zip(ids, cases.items(), strict=True):
            invoice = source["invoices"][0]
            keys = ["case/" + ref, "document/" + invoice["document"]]
            keys.extend("line/" + r["line"] for r in source["orders"])
            keys.extend("receipt/" + r["event"] for r in source["receipts"])
            keys.extend("allocation/" + r["allocation"] for r in source["allocations"])
            self._reserve(case_id, keys)
            self._append(case_id, UUID(result["id"]), source, "import", None, None)
        return result

    def _append(
        self,
        case_id: UUID,
        batch_id: UUID,
        source: Source,
        action: str,
        previous: Data | None,
        note: Data | None,
    ) -> Data:
        prior = previous or {}
        result = evaluate(source)
        flags = set(result["flags"])
        old = set(prior.get("flags", []))
        version = prior.get("version", 0) + 1
        snapshot = prior["snapshot"] if note else str(uuid4())
        body = {
            **result,
            "version": version,
            "snapshot": snapshot,
            "source": source,
            "source_digest": digest(source),
            "case_ref": source["invoices"][0]["case"],
            "note": note,
            "action": action,
            "role": self.role,
            "added": sorted(flags - old),
            "removed": sorted(old - flags),
        }
        self.db.execute(
            "INSERT INTO pf_review.revisions(tenant_id,case_id,version,batch_id,actor,body) "
            "VALUES (%s,%s,%s,%s,%s,%s)",
            (self.tenant, case_id, version, batch_id, self.actor, jsonb(body)),
        )
        write_audit(
            self.db,
            self.tenant,
            self.actor,
            "research." + action,
            "research_case",
            case_id,
            {"version": version, "snapshot": snapshot, "digest": digest(body)},
        )
        return self.case(case_id)

    def queue(self, cursor: UUID | None, limit: int, state: str | None) -> Data:
        rows = self.db.execute(
            "SELECT case_id,version,body->>'case_ref' AS case_ref,body->>'state' AS state,"
            "body->'source'->>'as_of' AS as_of, body->'source'->'complete' AS complete, "
            "body->'flags' AS flags,body->>'quantity_gap' AS quantity_gap,body->>'price_delta' AS price_delta "
            "FROM (SELECT DISTINCT ON (case_id) case_id,version,body FROM pf_review.revisions "
            "WHERE tenant_id=%s AND (%s::uuid IS NULL OR case_id>%s) ORDER BY case_id,version DESC) latest "
            "WHERE (%s::text IS NULL OR body->>'state'=%s) ORDER BY case_id LIMIT %s",
            (self.tenant, cursor, cursor, state, state, limit + 1),
        ).fetchall()
        return {
            "items": [
                {
                    "id": str(row["case_id"]),
                    "currency": "PKR",
                    **{k: v for k, v in row.items() if k != "case_id"},
                }
                for row in rows[:limit]
            ],
            "next_cursor": str(rows[limit - 1].get("case_id")) if len(rows) > limit else None,
        }

    def history(self, case_id: UUID, *, latest: bool = False) -> list[Data]:
        sql = "SELECT body,batch_id,created_at,actor FROM pf_review.revisions WHERE tenant_id=%s AND case_id=%s "
        if latest:
            rows = self.db.execute(
                sql + "ORDER BY version DESC LIMIT 1", (self.tenant, case_id)
            ).fetchall()
        else:
            rows = self.db.execute(sql + "ORDER BY version", (self.tenant, case_id)).fetchall()
        if not rows:
            raise Problem(404, "Case unavailable.")
        return [
            {
                "id": str(case_id),
                "batch_id": str(r["batch_id"]),
                "at": r["created_at"].isoformat(),
                "actor": str(r["actor"]),
                **r["body"],
            }
            for r in rows
        ]

    def case(self, case_id: UUID, version: int | None = None) -> Data:
        result = self.history(case_id, latest=True)[0]
        if version is not None and result["version"] != version:
            raise conflict("Evidence changed. Reload the case before continuing.")
        return result

    def note(self, case_id: UUID, version: int, note: Data) -> Data:
        current = self.case(case_id, version)
        return self._append(
            case_id, UUID(current["batch_id"]), current["source"], "note", current, note
        )

    def receipts(
        self, case_id: UUID, version: int, csv_text: str, as_of: str, confirm: str | None = None
    ) -> Data:
        self.admin()
        current = self.case(case_id, version)
        source = append_receipts(current["source"], csv_text)
        changed = source != current["source"]
        # Both values are canonical UTC instants with seconds precision.
        if as_of < source["as_of"] or (changed and as_of == source["as_of"]):
            raise Invalid("Use a later receipt cutoff for new evidence.")
        if changed:
            source["as_of"] = as_of
        fingerprint = digest([str(case_id), version, source])
        if confirm is None:
            return {
                **evaluate(source),
                "digest": fingerprint,
                "changed": changed,
                "version": version,
                "reference_only": True,
                "as_of": source["as_of"],
            }
        if confirm != fingerprint:
            raise conflict("Receipt file changed. Preview it again.")
        if not changed:
            return current
        existing = {r["event"] for r in current["source"]["receipts"]}
        keys = ["receipt/" + r["event"] for r in source["receipts"] if r["event"] not in existing]
        self._reserve(case_id, keys)
        batch = self._batch(fingerprint, [case_id])
        return self._append(case_id, UUID(batch["id"]), source, "receipt", current, None)
