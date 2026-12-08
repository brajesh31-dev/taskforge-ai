# TaskForge AI handbook

## Install and reproduce

Use Git and Python 3.11 or newer for static analysis, cached draft checks and diversity. The Harbor 0.25 release requires Python 3.12 or newer. Use a Linux-container Docker engine for the full replay. On Windows, add Git and Docker Desktop to PATH and use the virtual environment executable directly if activation is disabled.

```sh
git clone https://github.com/brajesh31-dev/taskforge-ai.git
cd taskforge-ai
python -m venv .venv
# On Windows, use .venv/Scripts/python.exe for these commands.
.venv/bin/python -m pip install -e '.[harbor]'
.venv/bin/python -m factory all --backend replay
```

Run full reproduction in a disposable checkout. The command writes a fresh plan, task packages and reports in the current workspace. Keep archived reports in the original checkout for comparison. The first run needs network access for Click source, container builds and the upstream novelty check.

## Commands and configuration

| Command | Input and output |
|---|---|
| `analyze` | Fetch pinned Click and write `.work/surface.json`. |
| `plan` | Validate taxonomy anchors and write `plan.json`. |
| `build-image`, `baseline` | Build the base environment and record passing upstream tests. |
| `generate ID --backend replay` | Check and reuse the cached draft for ID. |
| `generate ID --backend claude-code` | Invoke the Claude CLI from a detached worktree. |
| `generate ID --backend anthropic` | Send structured edit prompts through the optional Anthropic SDK. |
| `package ID` | Derive feature test lists and build the Harbor task layout. Run baseline first. |
| `validate ID --max-mutants 40` | Package, grade, sample mutations, check novelty and lint. |
| `diversity` | Calculate overlap of changed source symbols. |
| `harbor ID` | Run Harbor NOP and oracle against the packaged task. |
| `all --backend replay --rebaseline` | Rebuild the baseline and run the complete five-task benchmark. |
| `pin-image` | Write a digest override to `.work/image.lock.json`. |
| `faulty` | Prepare seeded failure cases for development. |

Use `taskforge COMMAND --help` for flags or `python -m factory COMMAND --help` for the legacy invocation. `TASKFORGE_WORKSPACE` sets the absolute workspace used for plans, drafts, tasks, scratch files and reports. A wheel installation otherwise uses the working directory. Templates and the default digest ship inside the package. Benchmark data lives in the repository checkout.

Both live backends support `--model` and `--max-retries`. The Anthropic backend requires `pip install -e '.[anthropic]'` and `ANTHROPIC_API_KEY` in the process environment. Configure the Claude CLI separately for the CLI backend. Live runs can incur charges. Cached reports retain original provider metadata and cost where available. Anthropic records tokens. Live provider calls were outside the release candidate verification scope.

## Task and evaluation model

The five taxonomy entries specify a behavior, category, source anchors, and identifier checks. A draft contains an instruction, patch, feature test module, prompt and metadata. Harbor packages add an environment, reference solution, verifier and node ID manifests. Keep the pinned Click commit consistent across the plan, Dockerfile and task manifest.

Fail-to-pass (F2P) tests must pass with the reference patch and fail at the base. Pass-to-pass (P2P) regressions come from the pristine Click baseline. The grade is the share of passing F2P tests when all required P2P outcomes are acceptable. Missing P2P outcomes force zero. Missing verifier results are infrastructure failures. Candidate checks include NOP 0.0, oracle 1.0, six F2P tests, mutation kills of at least 80%, lint and identifier novelty. The novelty baseline follows upstream main, so its outcome can vary over time. Diversity requires unique categories and maximum pairwise Jaccard of 0.5 over touched source symbols.

Mutation sampling is deterministic for a given patch, AST implementation and cap. The mutation suite probes test sensitivity. Review surviving mutations and parity with archived results in the per-task reports. Repair gives the live provider validation feedback and stores attempt metadata. Replay uses historic drafts without repairing them.

## Isolation and troubleshooting

Harbor configures a separate verifier and transfers the agent's source artifacts. Native verification uses temporary containers with networking disabled and read-only test mounts. These configurations target development benchmarks. The current verifier imports candidate code in the pytest process alongside check code. Public tasks include their solutions and tests. See [Security](../SECURITY.md) for the trust model.

- If a command cannot find Git, Docker or Harbor, check the executable on PATH and verify the Python environment used to install Harbor.
- If Docker build fails, inspect registry access, the image digest and network availability. Preserve the default digest when comparing historical runs.
- For null rewards, inspect pytest and container logs before comparing scores.
- For lint errors, read the per-task lint log and verify the installed Harbor version.
- When making local changes, run `python -m pytest`, `ruff check .`, `python -m factory.site_builder`, and `python -m build`.

Read the [original engineering report](../TECHNICAL.md) and [archived results](../reports/summary.md) for benchmark provenance. See [Contributing](../CONTRIBUTING.md) for release steps.
