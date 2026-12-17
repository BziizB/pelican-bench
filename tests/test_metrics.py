"""Check structural SVG metrics against static XML fixtures."""

from fixtures import FIXTURE_BROKEN_SVG, FIXTURE_GOOD_SVG
from pelican_bench.metrics import analyze_svg, score


def test_good_svg():
    metrics = analyze_svg(FIXTURE_GOOD_SVG)

    assert metrics.valid_xml is True
    assert metrics.is_svg is True
    assert metrics.has_viewbox is True
    assert metrics.circle_count >= 2
    assert metrics.path_count >= 5
    assert metrics.element_count >= 20
    assert metrics.byte_size == len(FIXTURE_GOOD_SVG.encode())
    assert metrics.errors == []
    assert score(metrics) >= 80


def test_broken_svg():
    metrics = analyze_svg(FIXTURE_BROKEN_SVG)

    assert metrics.valid_xml is False
    assert metrics.errors
    assert score(metrics) == 0


def test_non_svg_xml():
    metrics = analyze_svg("<html><body/></html>")

    assert metrics.valid_xml is True
    assert metrics.is_svg is False


def test_svg_without_namespace():
    metrics = analyze_svg(
        '<svg><circle cx="10" cy="10" r="5"/><circle cx="30" cy="10" r="5"/></svg>'
    )

    assert metrics.circle_count == 2
