"""Read-only finance projections. One complete synthetic company snapshot per request."""

import csv
import io
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from decimal import ROUND_HALF_UP, Decimal, localcontext
from itertools import combinations

from ap_invoice.domain.research import ID, Invalid, canonical

type Row = dict[str, str]
type Tables = dict[str, list[Row]]
ZERO = Decimal(0)
NA = "—"
SCALE = {"PKR": 2, "USD": 2, "EUR": 2, "GBP": 2, "AED": 2, "SAR": 2, "JPY": 0, "KWD": 3, "BHD": 3}
HEADERS = {
    "sales": "line,customer,currency,contract,valid_until,rate,complete,basis,deliveries,returns,billed",
    "invoices": "invoice,customer,currency,gross,credits,settled,outstanding,due,dispute",
    "payments": "transfer,customer,currency,amount,references",
    "batches": "batch,currency,collected,refunds,fees,withheld,reserve,tax",
    "deposits": "deposit,batch,currency,amount",
    "accounts": "account,name,currency,opening,closing,active",
    "entries": "journal,date,currency,account,debit,credit",
    "examples": "reference,account,memo",
    "requests": "request,currency,memo",
    "scans": "reference,currency,raw,confidence,source,page,box,parser,correction,reviewer",
    "amounts": "reference,label,currency,amount,pkr_rate",
}


def sample() -> Row:
    rows = {
        "sales": [
            "S1,C1,PKR,K1,2026-12-31,250,yes,gross,D1:60,R1:5,I1:40",
            "S2,C2,PKR,K2,2026-11-30,20,no,net,D2:10,-,-",
        ],
        "invoices": [
            "A,C1,PKR,50000,5000,30000,15000,2026-12-01,-",
            "B,C2,PKR,12000,0,0,-,2026-11-01,-",
            "C,C2,PKR,12000,0,0,-,2026-11-01,-",
            "D,C3,PKR,7000,0,0,-,2026-12-31,-",
            "E,C3,PKR,5000,0,0,-,2026-12-31,-",
            "F,C4,PKR,10000,0,0,-,2026-11-01,Damage",
            "G,C5,PKR,10000,0,0,-,2026-10-01,-",
        ],
        "payments": [
            "R2,C2,PKR,12000,-",
            "R3,C3,PKR,12000,D+E",
            "R4,C4,PKR,10000,F",
            "R5,C5,PKR,12000,G",
        ],
        "batches": ["P1,PKR,100000,5000,2000,0,0,0"],
        "deposits": ["BANK1,P1,PKR,92500"],
        "accounts": [
            "101,Cash,PKR,0,100,yes",
            "201,Revenue,PKR,0,-100,yes",
            "301,Service income,PKR,0,0,yes",
            "302,Parts income,PKR,0,0,yes",
        ],
        "entries": ["J1,2026-12-10,PKR,101,100,0", "J1,2026-12-10,PKR,201,0,100"],
        "examples": ["E1,201,Service sales", "E2,301,Service income", "E3,302,Parts sales"],
        "requests": ["M1,PKR,Service sales", "M2,PKR,Unclassified transfer"],
        "scans": [
            "S1,PKR,1O0,63,IMG1,1,11:25:300:99,reader/1,-,-",
            "S2,PKR,۱۰۵,85,IMG2,1,11:25:300:99,reader/1,105,Reviewer2",
        ],
        "amounts": [
            "U1,کل رقم Invoice,PKR,۱۲٬۳۴۵٫۶۷,-",
            "U2,Freight,USD,10.50,280",
            "U3,Tax,JPY,200,-",
            "U4,خدمات,KWD,1.235,10",
        ],
    }
    return {key: "\n".join([header, *rows[key]]) for key, header in HEADERS.items()}


def check(valid: object, message: str) -> None:
    if not valid:
        raise Invalid(message)


def day(raw: str) -> date:
    try:
        parsed = date.fromisoformat(raw)
        if raw == parsed.isoformat():
            return parsed
    except ValueError:
        pass
    raise Invalid("Use a valid date in YYYY-MM-DD format.")


def parse(files: Row) -> Tables:
    check(
        files.keys() == HEADERS.keys() and sum(map(len, files.values())) <= 200000,
        "Use the eleven template files, up to 200,000 characters in total.",
    )
    data: Tables = {}
    for key, header in HEADERS.items():
        columns = header.split(",")
        seen = set()
        reader = csv.reader(io.StringIO(files[key].removeprefix("\ufeff"), newline=""), strict=True)
        rows = []
        try:
            check(next(reader, []) == columns, f"{key}: restore the original header.")
            for pos, values in enumerate(reader, 2):
                prefix = f"{key}, row {pos}"
                check(
                    pos <= 201 and len(values) == len(columns),
                    prefix + ": check column count or the 200-row limit.",
                )
                check(
                    all(
                        v
                        and v.strip() == v
                        and len(v) <= 200
                        and all(unicodedata.category(c) not in {"Cf", "Cc", "Cs"} for c in v)
                        for v in values
                    ),
                    prefix + ": check empty fields, spaces or unsupported characters.",
                )
                row = dict(zip(columns, values, strict=True))
                for k in (
                    "line",
                    "customer",
                    "account",
                    "journal",
                    "reference",
                    "invoice",
                    "batch",
                    "transfer",
                    "deposit",
                    "request",
                ):
                    if k in row:
                        check(ID.fullmatch(row[k]), prefix + ": invalid identifier.")
                if "currency" in row:
                    check(row["currency"] in SCALE, prefix + ": unsupported currency.")
                if key != "entries":
                    check(values[0] not in seen, prefix + ": duplicate reference.")
                    seen.add(values[0])
                rows.append(row)
        except csv.Error as err:
            raise Invalid(f"{key}: malformed CSV.") from err
        data[key] = rows
    return data


def number(value: str, places: int, signed: bool = False) -> Decimal:
    raw = value.translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫٬", "01234567890123456789.,"))
    check(
        re.fullmatch(
            r"-?(?:[0-9]{1,12}|[0-9]{1,3}(?:,[0-9]{3}){1,3}|[0-9]{1,2}(?:,[0-9]{2}){1,3},[0-9]{3})(?:\.[0-9]+)?",
            raw,
        ),
        "Enter a decimal with valid digit grouping.",
    )
    check(
        len(raw.partition(".")[2]) <= places and (signed or not raw.startswith("-")),
        "Check the sign and decimal precision.",
    )
    return Decimal(raw.replace(",", ""))


def amount(row: Row, key: str, signed: bool = False) -> Decimal:
    return number(row[key], SCALE[row["currency"]], signed)


def fmt(value: Decimal, currency: str) -> str:
    return format(value.quantize(Decimal(1).scaleb(-SCALE[currency]), rounding=ROUND_HALF_UP), "f")


def references(raw: str, seen: set[str]) -> Decimal:
    result = ZERO
    if raw == "-":
        return result
    for pair in raw.split("+"):
        ref, _, qty = pair.partition(":")
        check(
            ID.fullmatch(ref) and ref not in seen,
            "Use unique document-line IDs for billing evidence.",
        )
        seen.add(ref)
        units = number(qty, 4)
        check(units > 0, "Evidence units must be positive.")
        result += units
    return result


def billing(rows: list[Row], cutoff: date) -> list[Row]:
    out = []
    seen: set[str] = set()
    for r in rows:
        c = r["currency"]
        rate = number(r["rate"], 4)
        check(
            r["complete"] in ("yes", "no") and r["basis"] in ("net", "gross"),
            "Choose yes/no and net/gross.",
        )
        delivered, returned, billed = (
            references(r[k], seen) for k in ("deliveries", "returns", "billed")
        )
        units = delivered - returned - billed
        issues = []
        if r["complete"] != "yes" or not delivered:
            issues.append("Incomplete delivery evidence")
        if (
            not ID.fullmatch(r["contract"])
            or not rate
            or r["valid_until"] == "-"
            or day(r["valid_until"]) < cutoff
        ):
            issues.append("Verify contract and rate")
        if r["basis"] == "net" and returned:
            issues.append("Net deliveries already include returns")
        if units >= 0 and not Decimal(fmt(units * rate, c)):
            issues.append("No billable amount at currency precision")
        if units < 0:
            issues.append("Check credit or prior billing")
        out.append(
            {
                "Line": r["line"],
                "Customer": r["customer"],
                "Currency": c,
                "Contract": r["contract"],
                "Eligible units": NA if issues else canonical(units),
                "Before tax": NA if issues else fmt(units * rate, c),
                "Evidence": f"{r['deliveries']} less returns {r['returns']} and bills {r['billed']}",
                "Status": "Hold" if issues else "Draft review",
                "Reason": ", ".join(issues) or "Delivery backed",
            }
        )
    return out


def age(due: str, cutoff: date) -> str:
    if due == "-":
        return "Unknown"
    days = (cutoff - day(due)).days
    for limit, label in ((0, "Current"), (30, "1–30"), (60, "31–60"), (90, "61–90")):
        if days <= limit:
            return label
    return "91+"


def receivables(rows: list[Row], cutoff: date) -> list[Row]:
    result = []
    for r in rows:
        c = r["currency"]
        balance = amount(r, "gross") - amount(r, "credits") - amount(r, "settled")
        bucket = age(r["due"], cutoff)
        issues = []
        if r["dispute"] != "-":
            issues.append("Dispute · " + r["dispute"])
        if balance < 0:
            issues.append("Overapplied credit")
        if r["outstanding"] != "-" and amount(r, "outstanding", True) != balance:
            issues.append("Source balance differs")
        result.append(
            {
                "Invoice": r["invoice"],
                "Customer": r["customer"],
                "Currency": c,
                "Open": fmt(balance, c),
                "Age": bucket if balance > 0 else "No due balance",
                "Status": "Hold" if issues else "Open" if balance else "Settled",
                "Reason": ", ".join(issues) or "Reconstructed",
                "Reminder": "Disabled",
            }
        )
    return result


def transfers(rows: list[Row], ar: list[Row]) -> list[Row]:
    plans = []
    claims: Counter[str] = Counter()
    open_by_customer: dict[tuple[str, str], dict[str, Decimal]] = defaultdict(dict)
    for entry in ar:
        if entry["Status"] == "Open":
            open_by_customer[entry["Customer"], entry["Currency"]][entry["Invoice"]] = Decimal(
                entry["Open"]
            )
    cache: dict[tuple[str, str, Decimal], tuple[list[str], str]] = {}
    for r in rows:
        c = r["currency"]
        cash = amount(r, "amount")
        check(cash > 0, "Transfers must be positive.")
        eligible = open_by_customer[r["customer"], c]
        lookup = (r["customer"], c, cash)
        ranked = sorted(eligible, key=lambda k: (abs(eligible[k] - cash), k))
        refs = [] if r["references"] == "-" else r["references"].split("+")
        reason = ""
        portions: dict[str, Decimal] = {}
        if any(":" in ref for ref in refs):
            # Allocation instructions are atomic. Do not guess a missing portion.
            try:
                for pair in refs:
                    key, _, raw = pair.partition(":")
                    part = number(raw, SCALE[c])
                    check(
                        key in eligible and key not in portions and ZERO < part <= eligible[key],
                        "Check allocation",
                    )
                    portions[key] = part
                check(sum(portions.values(), ZERO) == cash, "Check allocation total")
                refs = list(portions)
            except Invalid:
                reason = "Check split amounts, references or holds"
        elif refs:
            if len(refs) != len(set(refs)) or not set(refs) <= eligible.keys():
                reason = "Check references, currency or holds"
            elif len(refs) > 1 and sum((eligible[k] for k in refs), ZERO) != cash:
                reason = "Split unclear"
        elif lookup in cache:
            refs, reason = cache[lookup]
        else:
            candidates = sorted(k for k in eligible if eligible[k] <= cash)
            if len(candidates) > 10:
                reason = "Too many candidates"
            else:
                for size in range(1, len(candidates) + 1):
                    for group in combinations(candidates, size):
                        if sum((eligible[k] for k in group), ZERO) != cash:
                            continue
                        if refs:
                            reason = "Ambiguous"
                            break
                        refs = list(group)
                    if reason:
                        break
                if not refs:
                    reason = "No exact match"
            cache[lookup] = (refs, reason)
        if not reason:
            claims.update(refs)
        plans.append((r, eligible, ranked, refs, reason, cash, portions))
    output = []
    for r, balances, order, keys, problem, value, split in plans:
        currency = r["currency"]
        if not problem and any(claims[k] > 1 for k in keys):
            problem = "Competing transfers"
        proposal = {} if problem else (split or {k: min(value, balances[k]) for k in keys})
        output.append(
            {
                "Transfer": r["transfer"],
                "Customer": r["customer"],
                "Currency": currency,
                "Candidates": ", ".join(order[:5]) or NA,
                "Proposed": ", ".join(k + " " + fmt(v, currency) for k, v in proposal.items())
                or NA,
                "Remaining": ", ".join(
                    k + " " + fmt(balances[k] - v, currency) for k, v in proposal.items()
                )
                or NA,
                "Proposed amount": fmt(sum(proposal.values(), ZERO), currency),
                "Unapplied": fmt(value - sum(proposal.values(), ZERO), currency),
                "Status": "Hold" if problem else "Review",
                "Reason": problem or "Confirm in source",
            }
        )
    return output


def settlements(rows: list[Row], bank: list[Row]) -> list[Row]:
    out = []
    known = {r["batch"] for r in rows}
    orphans: dict[tuple[str, Decimal], list[str]] = defaultdict(list)
    by_batch: dict[str, list[Row]] = defaultdict(list)
    for d in bank:
        by_batch[d["batch"]].append(d)
        if d["batch"] not in known:
            orphans[d["currency"], amount(d, "amount")].append(d["deposit"])
        check(amount(d, "amount") > 0, "Bank deposit amounts must be positive.")
    claimed: Counter[str] = Counter()
    for r in rows:
        c = r["currency"]
        gross = amount(r, "collected")
        expected = gross - sum(
            (amount(r, k) for k in ("refunds", "fees", "withheld", "reserve", "tax")), ZERO
        )
        linked = by_batch[r["batch"]]
        matches = orphans.get((c, expected), []) if not linked else []
        if len(matches) == 1:
            claimed.update(matches)
        problem = ""
        chosen: tuple[str, ...] = ()
        paid: Decimal | None = None
        if any(d["currency"] != c for d in linked):
            problem = "Currency mismatch"
        elif expected <= 0 or gross <= 0:
            problem = "Verify gross and deductions"
        elif not linked:
            problem = "Missing deposit"
        elif len(linked) > 10:
            problem = "Too many candidates"
        else:
            values = [amount(d, "amount") for d in linked]
            paid = sum(values, ZERO)
            # Strictly positive deposits have only one full-sum subset.
            if paid == expected:
                chosen = tuple(sorted(d["deposit"] for d in linked))
            elif paid > expected:
                for n in range(1, len(values)):
                    for indexes in combinations(range(len(values)), n):
                        if sum((values[i] for i in indexes), ZERO) != expected:
                            continue
                        if chosen:
                            chosen = ()
                            problem = "Ambiguous combinations"
                            break
                        chosen = tuple(sorted(linked[i]["deposit"] for i in indexes))
                    if problem:
                        break
            if not problem and paid != expected:
                problem = "Unexplained difference"
        out.append(
            {
                "Batch": r["batch"],
                "Currency": c,
                "Expected": fmt(expected, c),
                "Bank total": fmt(paid, c) if paid is not None else NA,
                "Residual": fmt(expected - paid, c) if paid is not None else NA,
                "Deposits": ", ".join(d["deposit"] for d in linked[:10]) or NA,
                "Possible orphan": (
                    matches[0] if len(matches) == 1 else "Multiple" if matches else NA
                ),
                "Candidate links": " + ".join(chosen) or NA,
                "Unlinked": ", ".join(
                    sorted(d["deposit"] for d in linked if d["deposit"] not in chosen)[:10]
                )
                or NA,
                "Fees": r["fees"],
                "Withheld": r["withheld"],
                "Reserve": r["reserve"],
                "Tax": r["tax"],
                "Status": "Hold" if problem else "Review",
                "Reason": problem or "Net agrees",
            }
        )
    for batch in out:
        if claimed[batch["Possible orphan"]] > 1:
            batch["Possible orphan"] = "Multiple"
            batch["Reason"] = "Competing batches"
    for d in bank:
        if d["batch"] not in known:
            out.append(
                {
                    "Batch": d["batch"],
                    "Currency": d["currency"],
                    "Expected": NA,
                    "Bank total": d["amount"],
                    "Residual": NA,
                    "Deposits": d["deposit"],
                    "Possible orphan": NA,
                    "Candidate links": NA,
                    "Unlinked": d["deposit"],
                    "Fees": NA,
                    "Withheld": NA,
                    "Reserve": NA,
                    "Tax": NA,
                    "Status": "Hold",
                    "Reason": "Missing processor batch",
                }
            )
    return out


def ledger(data: Tables, cutoff: date) -> tuple[list[Row], list[Row]]:
    chart = {r["account"]: r for r in data["accounts"]}
    check(
        all(a["active"] in ("yes", "no") for a in chart.values()),
        "Set account activity to yes or no.",
    )
    groups: dict[str, list[Row]] = defaultdict(list)
    for row in data["entries"]:
        groups[row["journal"]].append(row)
    movement: dict[str, Decimal] = defaultdict(Decimal)
    blocked: set[str] = set()
    reports = []
    for ref, lines in groups.items():
        c = lines[0]["currency"]
        debit = credit = ZERO
        errors = set()
        if len({r["account"] for r in lines}) == 1:
            errors.add("Single account journal")
        if len({r["date"] for r in lines}) != 1:
            errors.add("Multiple dates")
        for r in lines:
            stamp = day(r["date"])
            if not cutoff.replace(day=1) <= stamp <= cutoff:
                errors.add("Outside period")
            account = chart.get(r["account"])
            if not account or account["active"] != "yes":
                errors.add("Unknown or inactive account")
            if r["currency"] != c or (account and account["currency"] != r["currency"]):
                errors.add("Currency mismatch")
            dr, cr = amount(r, "debit"), amount(r, "credit")
            if bool(dr) == bool(cr):
                errors.add("Require one positive side")
            if r["currency"] == c:
                debit += dr
                credit += cr
        if debit != credit:
            errors.add("Unbalanced")
        if errors:
            blocked.update(line["account"] for line in lines)
        else:
            for line in lines:
                movement[line["account"]] += amount(line, "debit") - amount(line, "credit")
        mixed = "Currency mismatch" in errors
        reports.append(
            {
                "Journal": ref,
                "Currency": c if not mixed else NA,
                "Debit": NA if mixed else fmt(debit, c),
                "Credit": NA if mixed else fmt(credit, c),
                "Difference": NA if mixed else fmt(debit - credit, c),
                "Status": "Hold" if errors else "Review",
                "Reason": ", ".join(sorted(errors)) or "Balanced · verify classification",
            }
        )
    balances = []
    for code, a in chart.items():
        c = a["currency"]
        opening = amount(a, "opening", True)
        closing = amount(a, "closing", True)
        gap = opening + movement[code] - closing
        balances.append(
            {
                "Account": code,
                "Name": a["name"],
                "Currency": c,
                "Opening": fmt(opening, c),
                "Movement": fmt(movement[code], c),
                "Closing": fmt(closing, c),
                "Residual": NA if code in blocked else fmt(gap, c),
                "Status": "Hold" if code in blocked or gap else "Review",
                "Reason": "Invalid journal"
                if code in blocked
                else "Balance differs"
                if gap
                else "Balance agrees",
            }
        )
    return reports, balances


def tokens(s: str) -> set[str]:
    return {
        w
        for w in re.findall(r"[^\W\d_]+", unicodedata.normalize("NFKC", s).casefold())
        if len(w) > 1
    }


def mapping(data: Tables) -> list[Row]:
    chart = {r["account"]: r for r in data["accounts"] if r["active"] == "yes"}
    examples: dict[str, list[tuple[str, str, set[str]]]] = defaultdict(list)
    for example in data["examples"]:
        key = example["account"]
        if key in chart:
            examples[chart[key]["currency"]].append(
                (key, example["reference"], tokens(example["memo"]))
            )
    output = []
    for r in data["requests"]:
        words = tokens(r["memo"])
        scores: dict[str, tuple[Decimal, str]] = {}
        for key, reference, prior in examples[r["currency"]]:
            matched = words & prior
            if not matched:
                continue
            score = Decimal(len(matched)) / len(words | prior)
            scores[key] = max(scores.get(key, (ZERO, "")), (score, reference))
        ordered = sorted(scores, key=lambda k: (-scores[k][0], k))
        qualify = len(ordered) >= 3 and (
            len(ordered) == 3 or scores[ordered[2]][0] > scores[ordered[3]][0]
        )
        options = (
            " | ".join(f"{k} {chart[k]['name']} ({scores[k][1]})" for k in ordered[:3])
            if qualify
            else NA
        )
        output.append(
            {
                "Request": r["request"],
                "Currency": r["currency"],
                "Memo": r["memo"],
                "Suggestions": options,
                "Status": "Review" if qualify else "Hold",
                "Reason": "Prior examples only" if qualify else "Insufficient or tied evidence",
            }
        )
    return output


def language(rows: list[Row]) -> list[Row]:
    out = []
    for r in rows:
        c = r["currency"]
        value = amount(r, "amount")
        raw = r["pkr_rate"]
        if c == "PKR":
            check(raw in ("-", "1"), "PKR does not require conversion.")
        rate = Decimal(1) if c == "PKR" else None if raw == "-" else number(raw, 8)
        check(rate is None or rate > 0, "Use a positive PKR rate or leave it unresolved.")
        out.append(
            {
                "Reference": r["reference"],
                "Label": r["label"],
                "Currency": c,
                "Original": r["amount"],
                "Normalized": fmt(value, c),
                "PKR rate": raw,
                "PKR equivalent": NA if rate is None else fmt(value * rate, "PKR"),
                "Status": "Hold" if rate is None else "Review",
                "Reason": "Missing FX" if rate is None else "Check source",
            }
        )
    return out


def scans(rows: list[Row]) -> list[Row]:
    """Keep uncertain synthetic OCR text separate from financial amounts."""
    results: list[Row] = []
    areas: dict[tuple[str, str, int, int, int, int], list[int]] = defaultdict(list)
    for r in rows:
        check(
            re.fullmatch(r"[0-9]{1,3}", r["confidence"]) and int(r["confidence"]) <= 100,
            "Use confidence from 0 to 100.",
        )
        check(
            ID.fullmatch(r["source"])
            and re.fullmatch(r"[1-9][0-9]{0,3}", r["page"])
            and re.fullmatch(r"[\w.-]+/[\w.-]+", r["parser"]),
            "Supply a source, page and parser version.",
        )
        check(re.fullmatch(r"[0-9]{1,4}(?::[0-9]{1,4}){3}", r["box"]), "Use left:top:right:bottom.")
        left, top, right, bottom = map(int, r["box"].split(":"))
        check(left < right <= 1000 and top < bottom <= 1000, "Check scan coordinates.")
        areas[r["source"], r["page"], left, top, right, bottom].append(len(results))
        edited = r["correction"] != "-"
        check(
            edited == (r["reviewer"] != "-") and (not edited or ID.fullmatch(r["reviewer"])),
            "Pair any manual value with a reviewer alias.",
        )
        c = r["currency"]
        normalized = NA
        if edited:
            normalized = fmt(amount(r, "correction"), c)
        elif int(r["confidence"]) >= 90:
            try:
                normalized = fmt(amount(r, "raw"), c)
            except Invalid:
                normalized = NA
        results.append(
            {
                "Reference": r["reference"],
                "Currency": c,
                "Original": r["raw"],
                "Confidence": r["confidence"],
                "Normalized": normalized,
                "Source": r["source"] + " · p" + r["page"] + " · " + r["box"],
                "Parser": r["parser"],
                "Reviewer": r["reviewer"],
                "Status": "Hold" if normalized == NA else "Review",
                "Reason": "Inspect original"
                if normalized == NA
                else "Manual value"
                if edited
                else "Check transcription",
            }
        )
    for positions in areas.values():
        if len(positions) > 1:
            for i in positions:
                results[i].update(Status="Hold", Normalized=NA, Reason="Repeated scan region")
    return results


def instruction_signature(raw: str, currency: str) -> tuple[str, ...]:
    parts = []
    for entry in raw.split("+"):
        ref, sep, portion = entry.partition(":")
        if sep:
            try:
                entry = ref + ":" + fmt(number(portion, SCALE[currency]), currency)
            except Invalid:
                pass  # Malformed references already hold the entire transfer.
        parts.append(entry)
    return tuple(sorted(parts))


def insights(data: Tables, reports: Tables) -> Tables:
    buckets = ("Current", "1–30", "31–60", "61–90", "91+", "Unknown")
    groups: dict[tuple[str, str], dict[str, Decimal]] = defaultdict(lambda: defaultdict(Decimal))
    held: set[tuple[str, str]] = set()
    signals: list[Row] = []
    for row in reports["receivables"]:
        key = (row["Customer"], row["Currency"])
        balance = Decimal(row["Open"])
        if balance > 0:
            groups[key][row["Age"]] += balance
            if row["Status"] == "Hold":
                groups[key]["On hold"] += balance
                held.add(key)
    aging = [
        {
            "Customer": customer,
            "Currency": currency,
            **{b: fmt(Decimal(values[b]), currency) for b in (*buckets, "On hold")},
            "Status": "Hold" if (customer, currency) in held else "Review",
        }
        for (customer, currency), values in sorted(groups.items())
    ]

    def signature(r: Row) -> tuple[str, str, Decimal, str]:
        return (r["customer"], r["currency"], amount(r, "gross"), r["due"])

    counts = Counter(signature(r) for r in data["invoices"])
    for r in data["invoices"]:
        if r["due"] != "-" and counts[signature(r)] > 1:
            signals.append(
                {
                    "Source": "Invoices",
                    "Reference": r["invoice"],
                    "Currency": r["currency"],
                    "Status": "Review",
                    "Reason": "Repeated amount and due date",
                }
            )
    for source, identifier in (
        ("receivables", "Invoice"),
        ("cash", "Transfer"),
        ("settlements", "Batch"),
    ):
        for r in reports[source]:
            if r["Status"] == "Hold":
                signals.append(
                    {
                        "Source": source.title(),
                        "Reference": r[identifier],
                        "Currency": r["Currency"],
                        "Status": "Hold",
                        "Reason": r["Reason"],
                    }
                )
    patterns: dict[tuple[tuple[str, str, str, Decimal, Decimal], ...], list[str]] = defaultdict(
        list
    )
    journals: dict[str, list[tuple[str, str, str, Decimal, Decimal]]] = defaultdict(list)
    for line in data["entries"]:
        journals[line["journal"]].append(
            (
                line["date"],
                line["currency"],
                line["account"],
                amount(line, "debit"),
                amount(line, "credit"),
            )
        )
    for journal, entries in journals.items():
        patterns[tuple(sorted(entries))].append(journal)
    for pattern, refs in patterns.items():
        if len(refs) > 1:
            units = {entry[1] for entry in pattern}
            for ref in sorted(refs):
                signals.append(
                    {
                        "Source": "Journals",
                        "Currency": pattern[0][1] if len(units) == 1 else NA,
                        "Reference": ref,
                        "Reason": "Repeated journal pattern",
                        "Status": "Review",
                    }
                )
    for table, field in (("journals", "Journal"), ("balances", "Account")):
        for item in reports[table]:
            if item["Status"] == "Hold":
                signals.append(
                    {
                        "Source": table.title(),
                        "Currency": item["Currency"],
                        "Reference": item[field],
                        "Reason": item["Reason"],
                        "Status": "Hold",
                    }
                )
    payments: dict[tuple[str, str, Decimal, tuple[str, ...]], list[str]] = defaultdict(list)
    for payment in data["payments"]:
        if payment["references"] != "-":
            payments[
                payment["customer"],
                payment["currency"],
                amount(payment, "amount"),
                instruction_signature(payment["references"], payment["currency"]),
            ].append(payment["transfer"])
    for payment_key, transfers_found in payments.items():
        if len(transfers_found) > 1:
            for transfer in sorted(transfers_found):
                signals.append(
                    {
                        "Source": "Cash",
                        "Currency": payment_key[1],
                        "Reference": transfer,
                        "Reason": "Repeated payment instructions",
                        "Status": "Review",
                    }
                )
    # Compare only structurally valid journal rows. Reversals can be intentional.
    valid = {r["Journal"] for r in reports["journals"] if r["Status"] == "Review"}
    shapes = {
        tuple(sorted((currency, account, dr, cr) for _, currency, account, dr, cr in lines))
        for ref, lines in journals.items()
        if ref in valid
    }
    for journal_id, lines in journals.items():
        if journal_id not in valid:
            continue
        reverse = tuple(sorted((unit, account, cr, dr) for _, unit, account, dr, cr in lines))
        original = tuple(sorted((unit, account, dr, cr) for _, unit, account, dr, cr in lines))
        if reverse != original and reverse in shapes:
            signals.append(
                {
                    "Source": "Journals",
                    "Currency": lines[0][1],
                    "Reference": journal_id,
                    "Reason": "Possible journal reversal",
                    "Status": "Review",
                }
            )
    exposure = []
    for c in sorted({currency for _, currency in groups}):
        customers = {customer: values for (customer, unit), values in groups.items() if unit == c}
        totals = {
            customer: sum((values[b] for b in buckets), ZERO)
            for customer, values in customers.items()
        }
        total = sum(totals.values(), ZERO)
        unknown = sum((v["Unknown"] for v in customers.values()), ZERO)
        overdue = total - unknown - sum((v["Current"] for v in customers.values()), ZERO)
        at_risk = sum((v["On hold"] for v in customers.values()), ZERO)
        exposure.append(
            {
                "Currency": c,
                "Open": fmt(total, c),
                "Customers": str(len(totals)),
                "Overdue": fmt(overdue, c),
                "Overdue %": format(overdue * 100 / total, ".2f"),
                "Largest share %": format(max(totals.values()) * 100 / total, ".2f"),
                "Unknown due": fmt(unknown, c),
                "On hold": fmt(at_risk, c),
                "Status": "Hold" if at_risk or unknown else "Review",
            }
        )
    return {"aging": aging, "signals": signals, "exposure": exposure}


def summary(tables: Tables) -> list[Row]:
    currencies = {r["Currency"] for rows in tables.values() for r in rows if r["Currency"] != NA}
    result = []
    for c in sorted(currencies, key=lambda code: (code != "PKR", code)):
        invoices = [
            r for r in tables["receivables"] if r["Currency"] == c and Decimal(r["Open"]) > 0
        ]
        overdue = sum(
            (Decimal(r["Open"]) for r in invoices if r["Age"] not in ("Unknown", "Current")), ZERO
        )
        result.append(
            {
                "Currency": c,
                "Draft before tax": fmt(
                    sum(
                        (
                            Decimal(r["Before tax"])
                            for r in tables["billing"]
                            if r["Currency"] == c and r["Before tax"] != NA
                        ),
                        ZERO,
                    ),
                    c,
                ),
                "Outstanding": fmt(sum((Decimal(r["Open"]) for r in invoices), ZERO), c),
                "Overdue": fmt(overdue, c),
                "Unapplied": fmt(
                    sum(
                        (Decimal(r["Unapplied"]) for r in tables["cash"] if r["Currency"] == c),
                        ZERO,
                    ),
                    c,
                ),
                "Held rows": str(
                    sum(
                        r["Status"] == "Hold"
                        for rows in tables.values()
                        for r in rows
                        if r["Currency"] == c
                    )
                ),
            }
        )
    return result


def reconcile(data: Tables, reports: Tables) -> list[Row]:
    """Compare source totals to rendered balances without applying any proposal."""
    totals: dict[str, dict[str, Decimal]] = defaultdict(lambda: defaultdict(Decimal))
    held: set[str] = set()
    for r in data["invoices"]:
        t = totals[r["currency"]]
        for key in ("gross", "credits", "settled"):
            t[key] += amount(r, key)
    for r in data["payments"]:
        totals[r["currency"]]["incoming"] += amount(r, "amount")
    for r in data["batches"]:
        totals[r["currency"]]["net"] += amount(r, "collected") - sum(
            (amount(r, k) for k in ("refunds", "fees", "withheld", "reserve", "tax")), ZERO
        )
    for r in data["deposits"]:
        totals[r["currency"]]["bank"] += amount(r, "amount")
    settlement_holds = {r["Currency"] for r in reports["settlements"] if r["Status"] == "Hold"}
    # Count original deposits in their own currencies, even when the
    # processor batch currency disagrees or its displayed list is truncated.
    reviewed_batches = {r["Batch"] for r in reports["settlements"] if r["Status"] == "Review"}
    unresolved = Counter(
        d["currency"] for d in data["deposits"] if d["batch"] not in reviewed_batches
    )
    # A held journal may reference no known account, or span currencies.
    # Preserve the hold in every affected currency even without a balance row.
    blocked_journals = {r["Journal"] for r in reports["journals"] if r["Status"] == "Hold"}
    journal_holds: dict[str, set[str]] = defaultdict(set)
    for line in data["entries"]:
        if line["journal"] in blocked_journals:
            journal_holds[line["currency"]].add(line["journal"])
    ledger_holds: Counter[str] = Counter()
    for r in reports["balances"]:
        currency = r["Currency"]
        ledger_holds[currency] += int(r["Status"] == "Hold")
        totals[currency]["movement"] += Decimal(r["Movement"])
    for r in reports["receivables"]:
        t = totals[r["Currency"]]
        balance = Decimal(r["Open"])
        t["outstanding"] += max(ZERO, balance)
        t["excess"] += max(ZERO, -balance)
        if r["Status"] == "Hold":
            held.add(r["Currency"])
    for r in reports["cash"]:
        t = totals[r["Currency"]]
        t["proposed"] += Decimal(r["Proposed amount"])
        t["unapplied"] += Decimal(r["Unapplied"])
        if r["Status"] == "Hold":
            held.add(r["Currency"])
    output = []
    for c in sorted(totals.keys() | journal_holds.keys()):
        t = totals[c]
        ar = t["gross"] - t["credits"] - t["settled"] - t["outstanding"] + t["excess"]
        cash = t["incoming"] - t["proposed"] - t["unapplied"]
        issues = []
        bank = t["net"] - t["bank"]
        if bank or c in settlement_holds or unresolved[c]:
            issues.append("Review deposits")
        if ledger_holds[c] or journal_holds[c] or t["movement"]:
            issues.append("Review ledger")
        if ar or cash:
            issues.append("Totals differ")
        if c in held:
            issues.append("Review held records")
        if t["unapplied"]:
            issues.append("Unapplied cash")
        output.append(
            {
                "Currency": c,
                "Gross": fmt(t["gross"], c),
                "Credits": fmt(t["credits"], c),
                "Settled": fmt(t["settled"], c),
                "Outstanding": fmt(t["outstanding"], c),
                "Excess credit": fmt(t["excess"], c),
                "AR difference": fmt(ar, c),
                "Incoming": fmt(t["incoming"], c),
                "Proposed": fmt(t["proposed"], c),
                "Unapplied": fmt(t["unapplied"], c),
                "Cash difference": fmt(cash, c),
                "Net settlements": fmt(t["net"], c),
                "Bank deposits": fmt(t["bank"], c),
                "Bank difference": fmt(bank, c),
                "Unresolved deposits": str(unresolved[c]),
                "Ledger holds": str(ledger_holds[c]),
                "Journal holds": str(len(journal_holds[c])),
                "Status": "Hold" if issues else "Review",
                "Reason": ", ".join(issues) or "Totals agree",
            }
        )
    return output


def review(as_of: str, files: Row) -> Tables:
    with localcontext() as ctx:
        ctx.prec = 48
        cutoff = day(as_of)
        data = parse(files)
        ar = receivables(data["invoices"], cutoff)
        journals, balances = ledger(data, cutoff)
        reports = {
            "billing": billing(data["sales"], cutoff),
            "receivables": ar,
            "cash": transfers(data["payments"], ar),
            "settlements": settlements(data["batches"], data["deposits"]),
            "journals": journals,
            "balances": balances,
            "mapping": mapping(data),
            "scans": scans(data["scans"]),
            "language": language(data["amounts"]),
        }
        return {
            "summary": summary(reports),
            "reconciliation": reconcile(data, reports),
            **reports,
            **insights(data, reports),
        }
