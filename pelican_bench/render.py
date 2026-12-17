"""Render SVG strings and files to PNG using CairoSVG."""

from pathlib import Path


def render_png(svg: str, out_path: str | Path, width: int = 800) -> Path:
    """Render SVG text to a PNG with a white background and the given width."""
    try:
        import cairosvg
    except ImportError as exc:
        raise RuntimeError(
            "cairosvg is required for rendering; install pelican-bench dependencies"
        ) from exc
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cairosvg.svg2png(
        bytestring=svg.encode("utf-8"),
        write_to=str(out_path),
        output_width=width,
        background_color="white",
    )
    return out_path


def render_svg_file(
    svg_path: str | Path, png_path: str | Path | None = None, width: int = 800
) -> Path:
    """Render an SVG file, defaulting to a PNG beside the source file."""
    svg_path = Path(svg_path)
    if png_path is None:
        png_path = svg_path.with_suffix(".png")
    return render_png(svg_path.read_text(encoding="utf-8"), png_path, width)
