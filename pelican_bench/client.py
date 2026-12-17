"""Request SVG drawings from OpenAI-compatible Responses endpoints."""

import json
import re
from dataclasses import dataclass
from time import perf_counter
from types import TracebackType
from typing import Any, Self

import httpx

DEFAULT_PROMPT = "Generate an SVG of a pelican riding a bicycle"

_SVG_PATTERN = re.compile(r"<svg\b[^>]*>.*?</svg\s*>", re.IGNORECASE | re.DOTALL)
_FENCE_PATTERN = re.compile(r"```svg\s+(.*?)```", re.IGNORECASE | re.DOTALL)


@dataclass
class ModelReply:
    """A model response, its extracted drawing, and request metadata."""

    model: str
    raw_text: str = ""
    svg: str | None = None
    usage: dict[str, Any] | None = None
    latency_s: float = 0.0
    error: str | None = None


def extract_svg(text: str) -> str | None:
    """Return the first SVG block, preferring SVG-labeled Markdown fences."""
    for fence in _FENCE_PATTERN.finditer(text):
        match = _SVG_PATTERN.search(fence.group(1))
        if match:
            return match.group(0)
    match = _SVG_PATTERN.search(text)
    return match.group(0) if match else None


def _read_stream(response: httpx.Response) -> tuple[str, dict[str, Any] | None]:
    """Collect text deltas and usage from a Responses SSE stream."""
    chunks: list[str] = []
    usage = None
    for line in response.iter_lines():
        if not line.startswith("data:"):
            continue
        data = line[5:].strip()
        if data == "[DONE]":
            continue
        try:
            event = json.loads(data)
        except ValueError:
            continue
        if not isinstance(event, dict):
            continue
        event_type = event.get("type")
        if event_type == "response.output_text.delta":
            delta = event.get("delta")
            if isinstance(delta, str):
                chunks.append(delta)
        elif event_type == "response.completed":
            completed = event.get("response")
            if isinstance(completed, dict):
                value = completed.get("usage")
                if isinstance(value, dict):
                    usage = value
        elif event_type in {"error", "response.failed", "response.incomplete"}:
            raise ValueError(f"Response stream failed: {event_type}")
    return "".join(chunks), usage


def _read_json(response: httpx.Response) -> tuple[str, dict[str, Any] | None]:
    """Extract text and usage from a non-streaming Responses payload."""
    body = response.json()
    if not isinstance(body, dict):
        raise ValueError("Expected a JSON object in the response")
    if body.get("error") or body.get("status") in {"failed", "incomplete"}:
        raise ValueError("Endpoint returned a failed response")
    text = body.get("output_text")
    if not isinstance(text, str):
        chunks: list[str] = []
        for item in body.get("output", []):
            for content in item.get("content", []):
                if content.get("type") == "output_text":
                    chunks.append(content["text"])
        text = "".join(chunks)
    usage = body.get("usage")
    return text, usage if isinstance(usage, dict) else None


class PelicanClient:
    """A reusable synchronous client with a fallback for rejected streaming."""

    def __init__(
        self,
        base_url: str,
        api_key: str,
        timeout: float = 120.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        """Configure the endpoint; create the HTTP client on the first request."""
        self.base_url = base_url.rstrip("/")
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": (
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"
            ),
        }
        self.timeout = timeout
        self._transport = transport
        self._client: httpx.Client | None = None

    def generate_svg(self, model: str, prompt: str = DEFAULT_PROMPT) -> ModelReply:
        """Generate a drawing, returning request failures as reply errors."""
        started = perf_counter()
        try:
            if self._client is None:
                self._client = httpx.Client(
                    headers=self.headers,
                    timeout=self.timeout,
                    transport=self._transport,
                )
            url = f"{self.base_url}/responses"
            payload = {"model": model, "input": prompt, "stream": True}
            with self._client.stream("POST", url, json=payload) as response:
                retry = 400 <= response.status_code < 500
                if not retry:
                    if response.status_code != 200:
                        raise ValueError(f"HTTP {response.status_code}")
                    raw_text, usage = _read_stream(response)
            if retry:
                payload["stream"] = False
                response = self._client.post(url, json=payload)
                if response.status_code != 200:
                    raise ValueError(f"HTTP {response.status_code}")
                raw_text, usage = _read_json(response)
            return ModelReply(
                model=model,
                raw_text=raw_text,
                svg=extract_svg(raw_text),
                usage=usage,
                latency_s=perf_counter() - started,
            )
        except Exception as exc:
            message = " ".join(str(exc).split()) or type(exc).__name__
            return ModelReply(
                model=model, error=message[:240], latency_s=perf_counter() - started
            )

    def close(self) -> None:
        """Close the underlying HTTP connection pool, if one was created."""
        if self._client is not None:
            self._client.close()

    def __enter__(self) -> Self:
        """Return this client for use in a with statement."""
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Release connections when leaving a with statement."""
        self.close()
