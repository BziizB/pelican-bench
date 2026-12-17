"""Command-line entry points for benchmarking models and rendering SVG files."""

import argparse
import os
import sys
from pathlib import Path

from . import __version__
from .client import DEFAULT_PROMPT, PelicanClient
from .metrics import analyze_svg, score
from .render import render_png, render_svg_file
from .report import BenchResult, model_slug, write_report


def _run(args: argparse.Namespace) -> int:
    """Request each model's drawing and save a comparison report."""
    api_key = (
        args.api_key
        or os.environ.get("PELICAN_API_KEY")
        or os.environ.get("OPENAI_API_KEY")
    )
    if not api_key:
        print(
            "error: no API key; pass --api-key or set PELICAN_API_KEY",
            file=sys.stderr,
        )
        return 2
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    results: list[BenchResult] = []
    used_slugs: set[str] = set()
    with PelicanClient(args.base_url, api_key, timeout=args.timeout) as client:
        for model in args.model:
            base_slug = model_slug(model)
            slug = base_slug
            suffix = 2
            while slug in used_slugs:
                slug = f"{base_slug}-{suffix}"
                suffix += 1
            used_slugs.add(slug)
            reply = client.generate_svg(model, args.prompt)
            result = BenchResult(model=model, reply=reply)
            if reply.svg:
                result.svg_path = out_dir / f"{slug}.svg"
                result.svg_path.write_text(reply.svg, encoding="utf-8")
                result.metrics = analyze_svg(reply.svg)
                try:
                    result.png_path = render_png(reply.svg, out_dir / f"{slug}.png")
                except Exception as exc:
                    result.render_error = str(exc)
            results.append(result)
            if reply.error:
                print(f"{model}: ERROR {reply.error}")
            elif result.metrics is not None:
                print(
                    f"{model}: score={score(result.metrics)} "
                    f"svg={result.metrics.byte_size}B latency={reply.latency_s:.2f}s"
                )
            else:
                print(f"{model}: ERROR no SVG found in response")
    report_path = write_report(results, out_dir)
    print(f"Report: {report_path}")
    return 0 if any(result.reply.svg for result in results) else 1


def _render(args: argparse.Namespace) -> int:
    """Analyze an existing SVG and render it to a PNG file."""
    try:
        svg_path = Path(args.file)
        if not svg_path.is_file():
            print(f"error: file not found: {svg_path}", file=sys.stderr)
            return 1
        metrics = analyze_svg(svg_path.read_text(encoding="utf-8"))
        print(f"valid_xml: {metrics.valid_xml}")
        print(f"score: {score(metrics)}")
        print(f"elements: {metrics.element_count}")
        print(f"circles: {metrics.circle_count}")
        print(f"paths: {metrics.path_count}")
        print(f"bytes: {metrics.byte_size}")
        output_path = render_svg_file(svg_path, args.out, args.width)
        print(output_path)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


def main(argv: list[str] | None = None) -> int:
    """Parse command-line arguments and return the selected command's exit code."""
    parser = argparse.ArgumentParser(
        prog="pelican-bench", description="Compare LLM-generated pelican SVG drawings."
    )
    parser.add_argument(
        "--version", action="version", version=f"pelican-bench {__version__}"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    run_parser = subparsers.add_parser("run", help="Benchmark one or more models")
    run_parser.add_argument("--base-url", default="https://api.openai.com/v1")
    run_parser.add_argument("--model", action="append", required=True)
    run_parser.add_argument("--api-key", default=None)
    run_parser.add_argument("--out", default="pelican-report")
    run_parser.add_argument("--prompt", default=DEFAULT_PROMPT)
    run_parser.add_argument("--timeout", type=float, default=120.0)
    render_parser = subparsers.add_parser("render", help="Analyze and render an SVG file")
    render_parser.add_argument("file")
    render_parser.add_argument("--out", default=None)
    render_parser.add_argument("--width", type=int, default=800)
    args = parser.parse_args(argv)
    return _run(args) if args.command == "run" else _render(args)
