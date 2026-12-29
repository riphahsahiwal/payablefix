"""Read-only Frappe resource contract for a disconnected synthetic sandbox."""

import json
import re
from typing import Any
from urllib.parse import quote

import httpx

from ap_invoice.domain.purchase_review import review_purchases

KINDS = ("Purchase Order", "Purchase Receipt", "Purchase Invoice")
type Inventory = dict[tuple[str, str], str]
type Data = dict[str, Any]


class Stopped(ValueError):
    """Stop before publishing an incomplete or changed export."""


def require(condition: object) -> None:
    if not condition:
        raise Stopped("Check the sandbox permission, inventory and mapping.")


def identifier(value: object) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", value):
        raise Stopped("Invalid record ID.")
    return value


def reject_number(value: str) -> None:
    # This export contract sends decimal amounts as strings. Never round
    # untyped numbers, even in unused extra fields of a source document.
    raise Stopped("Expected a decimal string or integer flag.")


def unique(pairs: list[tuple[str, Any]]) -> Data:
    data = dict(pairs)
    require(len(data) == len(pairs))
    return data


class Reader:
    """GET only. No live transport, credentials, automatic redirects or writes."""

    def __init__(self, transport: httpx.MockTransport):
        require(isinstance(transport, httpx.MockTransport))
        self.transport = transport
        self.stopped = False

    def _get(self, client: httpx.Client, kind: str, name: str = "", offset: int = 0) -> Any:
        path = "/api/resource/" + quote(kind, safe="")
        params = {}
        if name:
            path += "/" + identifier(name)
        else:
            params = {
                "filters": json.dumps([["company", "=", "DEMO"], ["supplier", "=", "S1"]]),
                "fields": '["name","modified"]',
                "limit_start": str(offset),
                "limit_page_length": "10",
                "order_by": "name asc",
            }
        for attempt in range(2):
            try:
                with client.stream("GET", path, params=params) as response:
                    if response.status_code == 200:
                        require(
                            response.headers.get("content-type", "").split(";")[0].strip().lower()
                            == "application/json"
                        )
                        require(
                            response.headers.get("content-encoding", "identity").lower()
                            == "identity"
                        )
                        payload = bytearray()
                        for chunk in response.iter_bytes():
                            require(len(payload) + len(chunk) <= 256000)
                            payload.extend(chunk)
            except httpx.DecodingError:
                raise Stopped("Invalid sandbox encoding.") from None
            except httpx.TransportError:
                if attempt == 0:
                    continue
                raise Stopped("Sandbox transport unavailable.") from None
            if (
                response.status_code in (502, 503, 504)
                and "retry-after" not in response.headers
                and not attempt
            ):
                continue
            require(response.status_code == 200)
            try:
                body = json.loads(
                    payload,
                    object_pairs_hook=unique,
                    parse_constant=reject_number,
                    parse_float=reject_number,
                )
            except (ValueError, RecursionError):
                raise Stopped("Invalid sandbox response.") from None
            require(isinstance(body, dict) and set(body) == {"data"})
            return body["data"]
        raise Stopped("Sandbox request failed.")

    def read(self, manifest: Inventory) -> list[Data]:
        events: list[Data] = []
        docs = self.snapshot(manifest)
        try:
            # Validate parent, SKU and receipt links before projecting to flat events.
            review_purchases(docs, for_replay=True)
            for doc in docs:
                self._convert(doc, events)
        except (KeyError, TypeError, ValueError, OverflowError):
            self.stopped = True
            raise Stopped("Unsupported synthetic document. Check the purchase lifecycle.") from None
        return events

    def snapshot(self, manifest: Inventory) -> list[Data]:
        """Require the exact pre-approved name/revision inventory for every page."""
        require(not self.stopped)
        self.stopped = True
        result: list[Data] = []
        seen: set[tuple[str, str]] = set()
        require(isinstance(manifest, dict) and 0 < len(manifest) <= 300)
        children: dict[tuple[str, str], Data] = {}
        amended: set[tuple[str, str]] = set()
        for ref in manifest:
            require(isinstance(ref, tuple) and len(ref) == 2 and ref[0] in KINDS)
            identifier(ref[1])
        manifest = manifest.copy()
        require(all(isinstance(v, str) and v.strip() and len(v) <= 128 for v in manifest.values()))
        try:
            with httpx.Client(
                base_url="https://sandbox.invalid",
                transport=self.transport,
                timeout=5,
                follow_redirects=False,
                trust_env=False,
            ) as client:
                for kind in KINDS:
                    offset = 0
                    previous = ""
                    while True:
                        page = self._get(client, kind, offset=offset)
                        require(isinstance(page, list) and len(page) <= 10)
                        for summary in page:
                            require(
                                isinstance(summary, dict) and set(summary) == {"name", "modified"}
                            )
                            name = identifier(summary["name"])
                            require(name > previous)
                            previous = name
                            key = (kind, name)
                            require(
                                key not in seen
                                and key in manifest
                                and manifest[key]
                                and summary["modified"] == manifest[key]
                            )
                            seen.add(key)
                            doc = self._get(client, kind, name)
                            require(
                                isinstance(doc, dict)
                                and doc["doctype"] == kind
                                and doc["name"] == name
                                and doc["modified"] == manifest[key]
                            )
                            require(
                                doc["company"] == "DEMO"
                                and doc["supplier"] == "S1"
                                and doc["currency"] == "PKR"
                            )
                            require(isinstance(doc["items"], list) and 0 < len(doc["items"]) <= 100)
                            for line in doc["items"]:
                                require(
                                    isinstance(line, dict)
                                    and line.get("parent", name) == name
                                    and line.get("parenttype", kind) == kind
                                    and line.get("parentfield", "items") == "items"
                                )
                                child = (kind, identifier(line.get("name")))
                                prior = children.get(child)
                                if prior is not None:
                                    # The offline lifecycle permits unchanged line IDs
                                    # only across one cancelled invoice and its replacement.
                                    require(kind == "Purchase Invoice" and child not in amended)
                                    old, active = (
                                        (prior, doc)
                                        if prior.get("docstatus") == 2
                                        else (doc, prior)
                                    )
                                    require(
                                        type(old.get("docstatus")) is int
                                        and old["docstatus"] == 2
                                        and type(active.get("docstatus")) is int
                                        and active["docstatus"] == 1
                                        and active.get("amended_from") == old["name"]
                                        and not old.get("amended_from")
                                        and not old.get("is_return")
                                        and not active.get("is_return")
                                    )
                                    amended.add(child)
                                else:
                                    children[child] = doc
                            result.append(doc)
                        if len(page) < 10:
                            break
                        offset += len(page)
                require(seen == manifest.keys())
                # Re-read the list after the last detail. A moving snapshot cannot
                # support an allocation, even when all of its original IDs exist.
                for kind in KINDS:
                    cursor = 0
                    previous = ""
                    confirmed: set[str] = set()
                    while True:
                        summaries = self._get(client, kind, offset=cursor)
                        require(isinstance(summaries, list) and len(summaries) <= 10)
                        for record in summaries:
                            require(
                                isinstance(record, dict) and set(record) == {"name", "modified"}
                            )
                            name = identifier(record["name"])
                            require(name > previous)
                            previous = name
                            require(
                                name not in confirmed and record["modified"] == manifest[kind, name]
                            )
                            confirmed.add(name)
                        cursor += len(summaries)
                        if len(summaries) < 10:
                            break
                    require(confirmed == {n for k, n in manifest if k == kind})
        except (KeyError, TypeError, ValueError, OverflowError):
            raise Stopped(
                "Incomplete or unsupported sandbox snapshot. Restart from the last verified export."
            ) from None
        self.stopped = False
        return result

    @staticmethod
    def _convert(d: Data, out: list[Data]) -> None:
        require(d["company"] == "DEMO" and d["supplier"] == "S1" and d["currency"] == "PKR")
        require(
            type(d["docstatus"]) is int
            and d["docstatus"] == 1
            and not d.get("is_return")
            and not d.get("amended_from")
        )
        kind = d["doctype"]
        items = d["items"]
        require(isinstance(items, list) and 0 < len(items) <= 100)
        if kind == "Purchase Invoice":
            require(type(d["update_stock"]) is int and d["update_stock"] == 0 and len(items) == 1)
        for item in items:
            row = {
                "seq": len(out) + 1,
                "doctype": kind,
                "company": "DEMO",
                "supplier": "S1",
                "currency": "PKR",
                "permissions": ["read"],
                "docstatus": 1,
                "name": identifier(item["name"]),
                "qty": item["qty"],
                "uom": identifier(item["uom"]),
            }
            require(
                len(out) < 1000
                and isinstance(item["qty"], str)
                and re.fullmatch(r"[0-9]{1,9}(?:\.[0-9]{1,4})?", item["qty"])
            )
            if kind == "Purchase Order":
                row.update(rate=item["rate"], used=item["custom_prior_qty"])
            elif kind == "Purchase Receipt":
                row.update(purchase_order_item=identifier(item["purchase_order_item"]))
            else:
                row.update(
                    name=d["name"],
                    po_detail=identifier(item["po_detail"]),
                    rate=item["rate"],
                    bill_no=identifier(d["bill_no"]),
                    case=identifier(d["custom_case"]),
                    update_stock=0,
                )
            out.append(row)
