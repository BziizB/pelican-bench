# pelican-bench

[![CI](https://github.com/BziizB/pelican-bench/actions/workflows/ci.yml/badge.svg)](https://github.com/BziizB/pelican-bench/actions/workflows/ci.yml)

Benchmark LLMs with Simon Willison's
["pelican riding a bicycle" SVG test](https://simonwillison.net/tags/pelicans/).
Ask several models for the same drawing, render their SVGs to PNGs, and compare
the images, structural scores, token usage, latency, and errors in an HTML report.

Works with any OpenAI-compatible endpoint that supports the Responses API.
Requests use the streaming Responses API first, with a non-streaming fallback
when the endpoint rejects the streaming request with a 4xx response.

## Install

Requires Python 3.11 or newer. The package is not on PyPI yet, so install
from GitHub:

```sh
pip install git+https://github.com/BziizB/pelican-bench.git
```

Or as an isolated CLI with pipx:

```sh
pipx install git+https://github.com/BziizB/pelican-bench.git
```

CairoSVG needs the system Cairo library. On Debian or Ubuntu, install it with:

```sh
sudo apt-get update
sudo apt-get install -y libcairo2
```

To install from a source checkout, including development dependencies:

```sh
pip install -e ".[dev]"
```

## Usage

Set your API key and choose one or more models available at your endpoint:

```sh
export PELICAN_API_KEY=...
pelican-bench run --base-url https://api.openai.com/v1 --model gpt-5 --model gpt-5-mini --out report/
```

Open `report/index.html` in a browser to compare the drawings. The default prompt
is `Generate an SVG of a pelican riding a bicycle`.

Render and score an existing SVG locally:

```sh
pelican-bench render drawing.svg
```

This prints structural metrics and writes `drawing.png` beside the SVG. Rendering
does not need an API key.

Options for `run`:

| Option | Purpose and default |
| --- | --- |
| `--model MODEL` | Required model identifier; repeat to compare multiple models. |
| `--base-url URL` | API base URL; defaults to `https://api.openai.com/v1`. |
| `--api-key KEY` | API key; takes precedence over `PELICAN_API_KEY`, then `OPENAI_API_KEY`. |
| `--out DIRECTORY` | Report directory; defaults to `pelican-report`. |
| `--prompt TEXT` | Override the default drawing prompt. |
| `--timeout SECONDS` | HTTP timeout in seconds; defaults to `120`. |

Options for `render`:

| Argument or option | Purpose and default |
| --- | --- |
| `file` | Required path to the SVG file. |
| `--out FILE` | PNG destination; defaults to the input path with a `.png` suffix. |
| `--width PIXELS` | PNG width; defaults to `800`. |

Use `pelican-bench --version` for the installed version and `--help` on either
command for usage details. `run` exits with status `0` if at least one model
returns an SVG, `1` if none does, and `2` if no API key is supplied. Individual
model or rendering failures are recorded in the report.

## Scoring

The score is a structural heuristic from 0 to 100:

| Check | Points |
| --- | --- |
| Valid XML | 20; invalid XML always scores 0 overall. |
| Root element is `svg` | 10 |
| Root has a `viewBox` attribute | 10 |
| Circle elements | 10 for one circle; 20 for two or more. |
| Path elements | 2 per path, up to 20. |
| Total elements, including the root | 1 per element, up to 20. |

The score measures SVG structure, not artistry. It does not verify that a drawing
depicts a pelican, a bicycle, or the requested scene. Compare the rendered images
to judge visual quality.

## Output files

Each benchmark run writes:

- `index.html`: a comparison report with images, metrics, usage, latency, and errors.
- `results.json`: a list of model results, scores, artifact filenames, and errors.
- `<model>.svg`: the extracted drawing, when a model returns an SVG.
- `<model>.png`: the rendered drawing, when rendering succeeds.

Model filenames use lowercase slugs with punctuation replaced by hyphens;
collisions receive numeric suffixes. Keep the PNGs beside `index.html` when
sharing the report.

## Development

Install the development dependencies and system Cairo library as described above,
then run:

```sh
python3 -m pytest -q
```

Tests use static SVG fixtures, mocked HTTP responses, and a fake client. No
network access or real API key is needed. CI runs the suite on Python 3.11 and 3.12.

## License

MIT. See [LICENSE](LICENSE).
