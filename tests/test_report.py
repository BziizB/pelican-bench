"""Check report artifacts, structural scores, and HTML escaping."""

import json

from fixtures import FIXTURE_GOOD_SVG
from pelican_bench.client import ModelReply
from pelican_bench.metrics import analyze_svg
from pelican_bench.render import render_png
from pelican_bench.report import BenchResult, model_slug, write_report


def test_model_slug():
    assert model_slug("GPT-6.3 Astra!") == "gpt-6-3-astra"
    assert model_slug("///") == "model"


def test_write_report(tmp_path):
    success = BenchResult(
        model="fake-a",
        reply=ModelReply(
            model="fake-a",
            raw_text=FIXTURE_GOOD_SVG,
            svg=FIXTURE_GOOD_SVG,
            usage={"total_tokens": 109},
            latency_s=1.5,
        ),
        metrics=analyze_svg(FIXTURE_GOOD_SVG),
        png_path=render_png(FIXTURE_GOOD_SVG, tmp_path / "fake-a.png"),
        svg_path=tmp_path / "fake-a.svg",
    )
    failure = BenchResult(
        model="fake-b", reply=ModelReply(model="fake-b", error="boom")
    )

    index_path = write_report([success, failure], tmp_path)

    assert index_path == tmp_path / "index.html"
    assert index_path.exists()
    html = index_path.read_text(encoding="utf-8")
    for expected in ("fake-a", "fake-b", "fake-a.png", "boom"):
        assert expected in html
    records = json.loads((tmp_path / "results.json").read_text(encoding="utf-8"))
    assert isinstance(records, list)
    assert len(records) == 2
    assert records[0]["metrics"]["score"] >= 80
    assert records[1]["error"] == "boom"


def test_write_report_escapes_html(tmp_path):
    model = "<script>x</script>"
    result = BenchResult(model=model, reply=ModelReply(model=model, error="boom"))

    index_path = write_report([result], tmp_path)

    html = index_path.read_text(encoding="utf-8")
    assert "&lt;script&gt;" in html
    assert "<script>x" not in html
