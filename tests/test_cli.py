"""Exercise CLI commands with local files and a fake model client."""

import pytest

from fixtures import FIXTURE_GOOD_SVG
from pelican_bench.cli import main
from pelican_bench.client import DEFAULT_PROMPT, ModelReply


def test_render_ok(tmp_path):
    svg_path = tmp_path / "in.svg"
    svg_path.write_text(FIXTURE_GOOD_SVG, encoding="utf-8")

    assert main(["render", str(svg_path)]) == 0
    assert (tmp_path / "in.png").exists()


def test_render_missing(tmp_path):
    assert main(["render", str(tmp_path / "nope.svg")]) == 1


def test_run_no_key(monkeypatch):
    monkeypatch.delenv("PELICAN_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    assert main(["run", "--model", "m"]) == 2


def test_run_success(tmp_path, monkeypatch):
    monkeypatch.setenv("PELICAN_API_KEY", "sk-test-fake")

    class FakePelicanClient:
        def __init__(self, base_url, api_key, timeout=120.0):
            assert api_key == "sk-test-fake"
            self.closed = False

        def generate_svg(self, model, prompt=DEFAULT_PROMPT):
            if model == "fake-a":
                return ModelReply(
                    model=model,
                    raw_text=FIXTURE_GOOD_SVG,
                    svg=FIXTURE_GOOD_SVG,
                    usage={"total_tokens": 5},
                    latency_s=0.1,
                )
            assert model == "fake-b"
            return ModelReply(model=model, error="down")

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            self.close()

        def close(self):
            self.closed = True

    monkeypatch.setattr("pelican_bench.cli.PelicanClient", FakePelicanClient)
    out_dir = tmp_path / "rep"

    assert main(
        ["run", "--model", "fake-a", "--model", "fake-b", "--out", str(out_dir)]
    ) == 0
    assert (out_dir / "index.html").exists()
    assert (out_dir / "fake-a.svg").exists()
    assert (out_dir / "fake-a.png").exists()


def test_version():
    with pytest.raises(SystemExit) as excinfo:
        main(["--version"])

    assert excinfo.value.code == 0
