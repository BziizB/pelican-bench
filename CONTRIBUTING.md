# Contributing to pelican-bench

Thanks for your interest! pelican-bench benchmarks LLMs with Simon Willison's
"pelican riding a bicycle" SVG test. Contributions of all sizes are welcome.

## Development setup

Requires Python 3.11+ and the system Cairo library (for CairoSVG rendering).

```sh
git clone https://github.com/BziizB/pelican-bench.git
cd pelican-bench
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

On Debian/Ubuntu, install Cairo with `sudo apt-get install libcairo2-dev`.

## Running tests

```sh
python -m pytest -q
```

All tests must pass before a PR is merged; CI runs the same suite on
Python 3.11 and 3.12.

## What to work on

- New scoring metrics for SVG structure and rendering quality
- Support for more endpoint quirks (streaming fallbacks, error shapes)
- Report improvements (HTML output, comparison views)
- Docs and examples, including real benchmark runs

## Pull requests

- Keep changes focused; one topic per PR.
- Add or update tests for behavior changes.
- Describe what you changed and why in the PR template.
- Don't commit API keys or endpoint credentials — tests use fake keys only.

## Reporting issues

Use the issue templates. For benchmark-result oddities, include the model
name, endpoint type (no keys), and the generated SVG if possible.
