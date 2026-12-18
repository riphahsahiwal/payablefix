"""Optional synthetic-only exception summaries. Never send invoice fields."""

from datetime import UTC, datetime
from threading import Lock
from time import monotonic

import httpx
from pydantic import BaseModel, ConfigDict

MODEL = "openai/gpt-oss-20b"
URL = "https://api.groq.com/openai/v1/chat/completions"

# The model can phrase a heading, never change the facts or suggest
# decisions. Restrict both the API schema and the local acceptance check.
HEADINGS = {
    "QTY_EXCEEDS_GRN": ("Check the delivery records.", "Review the quantities received."),
    "PRICE_ABOVE_CONTRACT": ("Check the agreed rate.", "Review the contract price."),
    "PRICE_ABOVE_PO": ("Check the order price.", "Review the purchase order rate."),
    "DUPLICATE_INVOICE": ("Check for a repeat invoice.", "Compare with earlier invoices."),
    "TAX_MISMATCH": ("Check the invoice tax.", "Review the tax calculation."),
    "TOTAL_MISMATCH": ("Check the invoice arithmetic.", "Review the totals."),
    "VENDOR_UNKNOWN": ("Check the supplier record.", "Review the supplier details."),
    "PO_NOT_FOUND": ("Check the order reference.", "Review the purchase order number."),
    "PO_CLOSED": ("Review the order status.", "Check the closed purchase order."),
    "CURRENCY_MISMATCH": ("Check the invoice currency.", "Review the billing currency."),
    "VENDOR_MISMATCH": ("Check the supplier on the order.", "Compare the supplier records."),
    "CREDIT_NOTE_REVIEW": ("Check the credit note.", "Review the original invoice."),
    "LOW_CONFIDENCE_FIELD": ("Compare with the original.", "Check the extracted values."),
}


class Summary(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    summary: str


class GroqExplainer:
    """One process-local daily budget per tenant and a shared provider breaker."""

    def __init__(self, transport: httpx.BaseTransport | None = None) -> None:
        self.transport = transport
        self._lock = Lock()
        self._day = datetime.now(UTC).date()
        self._used: dict[str, int] = {}
        self._cache: dict[tuple[str, str], str] = {}
        self._retry_after = 0.0

    def summary(self, tenant: str, code: str, *, synthetic: bool, key: str, cap: int) -> str | None:
        """Return a verified heading, or None to retain the complete rules-only draft."""
        if synthetic is not True or not key or not tenant or code not in HEADINGS or cap <= 0:
            return None
        with self._lock:
            today = datetime.now(UTC).date()
            if today != self._day:
                self._day = today
                self._used.clear()
                self._cache.clear()
            if (tenant, code) in self._cache:
                return self._cache[tenant, code]
            if monotonic() < self._retry_after or self._used.get(tenant, 0) >= cap:
                return None
            self._used[tenant] = self._used.get(tenant, 0) + 1
        try:
            result = self._request(code, key)
        except (httpx.HTTPError, ValueError, KeyError, TypeError, IndexError):
            # Never log provider exceptions, raw output or headers. Back off
            # for the entire worker instead of stalling every invoice line.
            with self._lock:
                self._retry_after = monotonic() + 60
            return None
        with self._lock:
            self._cache[tenant, code] = result
        return result

    def _request(self, code: str, key: str) -> str:
        schema = Summary.model_json_schema()
        schema["properties"]["summary"]["enum"] = list(HEADINGS[code])
        payload = {
            "model": MODEL,
            "messages": [
                {"role": "system", "content": "Pick the clearest heading for this AP exception."},
                {"role": "user", "content": code},
            ],
            "response_format": {
                "type": "json_schema",
                "json_schema": {"name": "heading", "strict": True, "schema": schema},
            },
            "max_completion_tokens": 256,
            "reasoning_effort": "low",
            "temperature": 0,
        }
        with httpx.Client(transport=self.transport, timeout=3, trust_env=False) as client:
            response = client.post(URL, headers={"Authorization": f"Bearer {key}"}, json=payload)
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
            result = Summary.model_validate_json(content).summary
        if result not in HEADINGS[code]:
            raise ValueError("Unverified summary")
        return result


groq = GroqExplainer()
