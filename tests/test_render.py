"""Render local SVG fixtures to PNG without network access."""

import pytest

from fixtures import FIXTURE_GOOD_SVG
from pelican_bench.render import render_png, render_svg_file

cairosvg = pytest.importorskip("cairosvg")


def test_render_png(tmp_path):
    out_path = tmp_path / "out.png"

    render_png(FIXTURE_GOOD_SVG, out_path)

    assert out_path.exists()
    assert out_path.stat().st_size > 0
    assert out_path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_render_svg_file(tmp_path):
    svg_path = tmp_path / "a.svg"
    svg_path.write_text(FIXTURE_GOOD_SVG, encoding="utf-8")

    result = render_svg_file(svg_path)

    assert result == tmp_path / "a.png"
    assert result.exists()
