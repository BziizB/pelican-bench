"""Objective XML checks and a simple structural SVG score."""

from collections import Counter
from dataclasses import dataclass, field
from xml.etree import ElementTree


@dataclass
class SvgMetrics:
    """XML validity, element counts, and the encoded size of a drawing."""

    valid_xml: bool
    is_svg: bool
    has_viewbox: bool
    element_count: int
    circle_count: int
    path_count: int
    rect_count: int
    text_count: int
    byte_size: int
    errors: list[str] = field(default_factory=list)


def analyze_svg(svg: str) -> SvgMetrics:
    """Parse SVG text and count elements by their namespace-free tag names."""
    byte_size = len(svg.encode("utf-8"))
    try:
        root = ElementTree.fromstring(svg)
    except ElementTree.ParseError as exc:
        return SvgMetrics(
            valid_xml=False,
            is_svg=False,
            has_viewbox=False,
            element_count=0,
            circle_count=0,
            path_count=0,
            rect_count=0,
            text_count=0,
            byte_size=byte_size,
            errors=[str(exc)],
        )
    counts = Counter(element.tag.rsplit("}", 1)[-1] for element in root.iter())
    return SvgMetrics(
        valid_xml=True,
        is_svg=root.tag.rsplit("}", 1)[-1] == "svg",
        has_viewbox="viewBox" in root.attrib,
        element_count=sum(counts.values()),
        circle_count=counts["circle"],
        path_count=counts["path"],
        rect_count=counts["rect"],
        text_count=counts["text"],
        byte_size=byte_size,
    )


def score(m: SvgMetrics) -> int:
    """Return a crude structural heuristic (0–100), not a visual quality score.

    Award 20 for valid XML, 10 for an SVG root, 10 for a viewBox, up to 20
    for circles, two per path (up to 20), and one per element (up to 20).
    Invalid XML always scores zero.
    """
    if not m.valid_xml:
        return 0
    total = 20 + 10 * m.is_svg + 10 * m.has_viewbox
    total += 20 if m.circle_count >= 2 else 10 if m.circle_count == 1 else 0
    total += min(m.path_count, 10) * 2 + min(m.element_count, 20)
    return min(total, 100)
