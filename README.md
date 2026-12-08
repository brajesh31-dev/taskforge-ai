![TaskForge AI — Generate. Validate. Benchmark. Automate.](docs/assets/banner.svg)

# TaskForge AI

TaskForge AI turns a fixed source revision into reproducible coding tasks and measures whether their tests distinguish a working implementation from the original code. The bundled benchmark uses Click and Harbor.

[Quick start](#quick-start) · [Architecture](#architecture) · [Benchmark](#benchmark) · [CLI and developer guide](docs/reference.md) · [Documentation site](https://brajesh31-dev.github.io/taskforge-ai/)

## Quick start

The core CLI uses Python 3.11+ and Git. The full benchmark requires Python 3.12+, Docker with Linux containers and network access for setup. Open a disposable checkout to preserve the archived benchmark artifacts.

```sh
git clone https://github.com/brajesh31-dev/taskforge-ai.git
cd taskforge-ai
python -m venv .venv
# PowerShell equivalent for the next two commands: .venv/Scripts/python.exe
.venv/bin/python -m pip install -e '.[harbor]'
.venv/bin/python -m factory all --backend replay
```

The installed entry point is `taskforge`. To check a cached draft without Docker or a model account, run `taskforge generate group-command-aliases --backend replay` from the checkout. The wheel includes runtime templates and the pinned image reference. The repository supplies the cached drafts and task packages.

## Architecture

A coding task can look convincing while its tests already pass on the base or miss obvious mistakes. TaskForge AI compares test outcomes before and after a reference patch, checks the regression suite, and mutates solved code to measure test sensitivity.

```mermaid
flowchart LR
    A[AST analysis] --> P[Taxonomy and anchors]
    P --> G[Cached replay or model draft]
    G --> K[Harbor package]
    K --> V[NOP and oracle validation]
    V --> M[Mutation, novelty, lint]
    V -->|Failure feedback for live generation| G
    M --> D[Diversity and Harbor trials]
    D --> R[Reports and static dashboard]
```

Python's AST indexes the public API and extension methods of Click 8.5.1 at `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`. Git supplies the pinned source and detached worktrees. Docker runs pytest, and Harbor runs its own NOP and oracle trials using the generated packages.

| Backend | Behavior | Verification |
|---|---|---|
| `replay` | Reuses repository snapshots without a paid request | All five caches checked locally |
| `claude-code` | Calls a configured CLI in a temporary Git worktree | Historical model artifacts available |
| `anthropic` | Uses the optional SDK to request structured edits | Live endpoint outside release candidate verification |

Use `taskforge --help` or the [CLI guide](docs/reference.md) for configuration, backend options, retry handling, package layout, grading, setup and troubleshooting.

## Benchmark

The bundled benchmark covers five distinct Click behaviors. The numbers below are from the [archived benchmark](reports/summary.md). Review per-task reports and workflow runs before using these figures as release verification.

| Task | Category | F2P | Mutation kills |
|---|---|---:|---:|
| `group-command-aliases` | Command dispatch | 10 | 23/25 |
| `option-conflicts-with` | Parameter interaction | 10 | 19/20 |
| `choice-allow-prefix` | Existing type behavior | 10 | 15/16 |
| `duration-param-type` | New parameter types | 26 | 32/33 |
| `option-help-groups` | Help rendering | 10 | 7/7 |

The archived run reported NOP 0.0, oracle 1.0 and clean Harbor lint across all five tasks. Its maximum pairwise Jaccard was 0.4 against a threshold of 0.5. The project targets mutation kills of at least 80%. See the [engineering report](TECHNICAL.md) for methodology and the [failure cases](reports/failure_cases.md) for examples of validation rejecting drafts.

## Project layout

| Path | Purpose |
|---|---|
| `factory/` | CLI, AST analysis, backend and evaluation implementation, templates |
| `generations/` | Cached drafts and metadata |
| `tasks/` | Harbor task packages |
| `reports/` | Archived benchmark and failure-case evidence |
| `docs/` | Static Docs site and developer reference |
| `tests/` | Engine unit tests and cached artifact integration checks |

## Development and deployment

```sh
python -m pip install -e '.[dev]'
python -m pytest
ruff check .
python -m factory.site_builder
python -m build
python -m twine check dist/*
```

The static site is generated from the benchmark report and task instructions. GitHub Pages serves HTML, CSS, and JavaScript. See [Contributing](CONTRIBUTING.md) for release procedure, [Security](SECURITY.md) for the verifier trust model and [Roadmap](ROADMAP.md) for release gates.

## Attribution and support

TaskForge AI is maintained by Brajesh Kumar. The pipeline is [MIT-licensed](LICENSE). The benchmark includes material derived from Click under its [BSD 3-Clause license](LICENSE-Click.txt).

Use [Support](SUPPORT.md) to report a problem. See [Accessibility](ACCESSIBILITY.md), [Code of Conduct](CODE_OF_CONDUCT.md), and [Citation](CITATION.cff).
