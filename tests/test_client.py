"""Exercise SVG extraction and Responses requests without network access."""

import json

import httpx

from fixtures import (
    FIXTURE_GOOD_SVG,
    FIXTURE_REPLY_NO_SVG,
    FIXTURE_REPLY_WITH_FENCE,
)
from pelican_bench.client import PelicanClient, extract_svg


def test_extract_svg_plain():
    assert extract_svg(FIXTURE_GOOD_SVG) == FIXTURE_GOOD_SVG


def test_extract_svg_fenced():
    assert extract_svg(FIXTURE_REPLY_WITH_FENCE) == FIXTURE_GOOD_SVG


def test_extract_svg_missing():
    assert extract_svg(FIXTURE_REPLY_NO_SVG) is None


def test_extract_svg_uppercase():
    svg = '<SVG viewBox="0 0 400 300"><circle cx="20" cy="20" r="10"/></SVG>'
    assert extract_svg(f"Here is the drawing: {svg} Enjoy!") == svg


def test_generate_svg_streaming_success():
    split = len(FIXTURE_GOOD_SVG) // 3
    chunks = (
        FIXTURE_GOOD_SVG[:split],
        FIXTURE_GOOD_SVG[split : 2 * split],
        FIXTURE_GOOD_SVG[2 * split :],
    )
    events = [
        {"type": "response.output_text.delta", "delta": chunk} for chunk in chunks
    ]
    events.append(
        {
            "type": "response.completed",
            "response": {
                "usage": {"input_tokens": 10, "output_tokens": 99, "total_tokens": 109}
            },
        }
    )
    sse_bytes = (
        "".join(f"data: {json.dumps(event)}\n\n" for event in events)
        + "data: [DONE]\n\n"
    ).encode("utf-8")

    def handler(request):
        assert json.loads(request.content)["stream"] is True
        return httpx.Response(
            200, content=sse_bytes, headers={"content-type": "text/event-stream"}
        )

    with PelicanClient(
        "https://example.test/v1",
        "sk-test-fake",
        transport=httpx.MockTransport(handler),
    ) as client:
        reply = client.generate_svg("test-model")

    assert reply.error is None
    assert reply.svg == FIXTURE_GOOD_SVG
    assert reply.usage["output_tokens"] == 99


def test_generate_svg_falls_back_to_json():
    stream_values = []

    def handler(request):
        stream = json.loads(request.content)["stream"]
        stream_values.append(stream)
        if stream is True:
            return httpx.Response(400, json={"error": "stream_required"})
        return httpx.Response(
            200,
            json={"output_text": FIXTURE_REPLY_WITH_FENCE, "usage": {"total_tokens": 7}},
        )

    with PelicanClient(
        "https://example.test/v1",
        "sk-test-fake",
        transport=httpx.MockTransport(handler),
    ) as client:
        reply = client.generate_svg("test-model")

    assert stream_values == [True, False]
    assert reply.svg == FIXTURE_GOOD_SVG
    assert reply.error is None
    assert reply.usage["total_tokens"] == 7


def test_generate_svg_hard_failure():
    def handler(request):
        return httpx.Response(500)

    with PelicanClient(
        "https://example.test/v1",
        "sk-test-fake",
        transport=httpx.MockTransport(handler),
    ) as client:
        reply = client.generate_svg("test-model")

    assert reply.error is not None
    assert "500" in reply.error
    assert reply.svg is None
