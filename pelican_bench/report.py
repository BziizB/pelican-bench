"""Write portable HTML comparisons and machine-readable benchmark results."""

import html
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from .client import ModelReply
from .metrics import SvgMetrics, score


@dataclass
class BenchResult:
    """A model reply with its analysis, saved artifacts, and rendering status."""

    model: str
    reply: ModelReply
    metrics: SvgMetrics | None = None
    png_path: Path | None = None
    svg_path: Path | None = None
    render_error: str | None = None


def model_slug(model: str) -> str:
    """Convert a model identifier into a lowercase, filesystem-friendly slug."""
    return re.sub(r"[^a-z0-9]+", "-", model.lower()).strip("-") or "model"


def _escape(value: object) -> str:
    """Escape any displayed value for an HTML text or quoted attribute context."""
    return html.escape(str(value), quote=True)


def _card(result: BenchResult) -> str:
    """Build one comparison card, escaping every displayed value."""
    parts = ['<section class="card">', f"<h2>{_escape(result.model)}</h2>"]
    if result.png_path is not None:
        parts.append(
            f'<img src="{_escape(result.png_path.name)}" '
            f'alt="{_escape(result.model)}">'
        )
    parts.append(
        f"<p>Score: {_escape(score(result.metrics) if result.metrics else 'n/a')}</p>"
    )
    if result.metrics is not None:
        m = result.metrics
        rows = [
            ("Valid XML", m.valid_xml),
            ("Is SVG", m.is_svg),
            ("viewBox", m.has_viewbox),
            ("Elements", m.element_count),
            ("Circles", m.circle_count),
            ("Paths", m.path_count),
            ("Rects", m.rect_count),
            ("Texts", m.text_count),
            ("Bytes", m.byte_size),
        ]
        parts.append("<table><tbody>")
        for label, value in rows:
            parts.append(
                f'<tr><th scope="row">{_escape(label)}</th><td>{_escape(value)}</td></tr>'
            )
        parts.append("</tbody></table>")
    parts.append(f"<p>Latency: {_escape(f'{result.reply.latency_s:.2f}s')}</p>")
    if result.reply.usage is not None:
        parts.append(
            f"<p>Usage:</p><pre>{_escape(json.dumps(result.reply.usage, indent=2))}</pre>"
        )
    if result.reply.error:
        parts.append(f'<p class="error">Error: {_escape(result.reply.error)}</p>')
    if result.render_error:
        parts.append(f'<p class="note">Render error: {_escape(result.render_error)}</p>')
    parts.append("</section>")
    return "\n".join(parts)


def write_report(results: list[BenchResult], out_dir: str | Path) -> Path:
    """Write index.html and results.json, referencing image filenames locally."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    document = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pelican Bench Report</title>
<style>
body { margin: 2rem; font-family: system-ui, sans-serif; background: #f5f6f8; color: #20242a; }
main { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 320px), 1fr)); gap: 1.5rem; }
.card { padding: 1.5rem; background: white; border: 1px solid #d9dde3; border-radius: 8px; min-width: 0; }
h2, p { overflow-wrap: anywhere; }
img { display: block; width: 100%; height: auto; }
table { width: 100%; border-collapse: collapse; }
th, td { padding: .35rem; text-align: left; border-bottom: 1px solid #e5e7eb; }
pre { white-space: pre-wrap; overflow-wrap: anywhere; }
.error { color: #a31919; }
.note { color: #704400; }
</style>
</head>
<body>
<h1>Pelican Bench Report</h1>
<p>Scores measure SVG structure, not visual quality or whether the drawing depicts the prompt.</p>
<main>
"""
    document += "\n".join(_card(result) for result in results)
    document += "\n</main>\n</body>\n</html>\n"
    index_path = out_dir / "index.html"
    index_path.write_text(document, encoding="utf-8")

    records: list[dict[str, Any]] = []
    for result in results:
        metrics = None
        if result.metrics is not None:
            metrics = asdict(result.metrics)
            metrics["score"] = score(result.metrics)
        records.append(
            {
                "model": result.model,
                "slug": model_slug(result.model),
                "error": result.reply.error,
                "latency_s": result.reply.latency_s,
                "usage": result.reply.usage,
                "svg_file": result.svg_path.name if result.svg_path else None,
                "png_file": result.png_path.name if result.png_path else None,
                "render_error": result.render_error,
                "metrics": metrics,
            }
        )
    (out_dir / "results.json").write_text(
        json.dumps(records, indent=2) + "\n", encoding="utf-8"
    )
    return index_path
