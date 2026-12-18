"""Exercise the optional provider with synthetic inputs and an offline transport."""

import json

import httpx
import pytest

from ap_invoice.integrations.groq import GroqExplainer


def test_synthetic_only_and_no_provider_secrets_in_prompt():
    requests: list[httpx.Request] = []

    def respond(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        body = json.loads(request.content)
        assert request.url == "https://api.groq.com/openai/v1/chat/completions"
        assert body["response_format"]["json_schema"]["strict"] is True
        assert b"test-key" not in request.content
        assert b"tenant-secret" not in request.content
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": '{"summary":"Check the delivery records."}'}}]
            },
        )

    provider = GroqExplainer(httpx.MockTransport(respond))
    args = ("tenant-secret", "QTY_EXCEEDS_GRN")
    assert provider.summary(*args, synthetic=False, key="test-key", cap=1) is None
    assert provider.summary(*args, synthetic=True, key="", cap=1) is None
    assert provider.summary(*args, synthetic=True, key="test-key", cap=0) is None
    assert provider.summary("t", "user content", synthetic=True, key="test-key", cap=1) is None
    assert not requests
    for _ in range(2):
        assert provider.summary(*args, synthetic=True, key="test-key", cap=1) == (
            "Check the delivery records."
        )
    assert provider.summary("tenant-secret", "TAX_MISMATCH", synthetic=True, key="x", cap=1) is None
    assert len(requests) == 1


@pytest.mark.parametrize(
    "answer",
    [
        '{"summary":"Approve payment of 100 now."}',
        '{"summary":"Check the delivery records.","decision":"approve"}',
        '{"summary":"Check the invoice tax."}',
        "bad json",
        "timeout",
        "rate limit",
    ],
)
def test_groq_rejects_unsupported_output_and_limits_retries(answer: str):
    calls = 0

    def respond(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if answer == "timeout":
            raise httpx.ReadTimeout("timeout")
        if answer == "rate limit":
            return httpx.Response(429)
        return httpx.Response(200, json={"choices": [{"message": {"content": answer}}]})

    provider = GroqExplainer(httpx.MockTransport(respond))
    for _ in range(5):
        assert provider.summary("t", "QTY_EXCEEDS_GRN", synthetic=True, key="x", cap=10) is None
    assert 1 <= calls <= 3
