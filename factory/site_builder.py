"""Render the static TaskForge AI documentation from archived reports."""

import json
import re
from html import escape

from factory import __version__, config
from factory.util import write_text

REPO = "https://github.com/brajesh31-dev/taskforge-ai"
SITE = "https://brajesh31-dev.github.io/taskforge-ai/"
DESCRIPTION = "Generate and evaluate reproducible coding tasks with Python, Docker, Harbor, and mutation testing."


def render(summary: dict) -> str:
    rows, cards = [], []
    for task in summary["tasks"]:
        task_id = task["task_id"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", task_id):
            raise ValueError(f"invalid task ID in benchmark summary: {task_id!r}")
        category = escape(task["category"].replace("_", " "))
        lint = {True: "Clean", False: "Findings"}.get(task["lint_clean"], "Unavailable")
        mutation = task["mutation"] or "Unavailable"
        match = re.fullmatch(r"(\d+)/(\d+) \(\d+%\)", mutation)
        meter = ""
        if match and int(match[2]) > 0:
            meter = f'<meter aria-label="Mutation kill rate for {task_id}" value="{match[1]}" max="{match[2]}"></meter>'
        values = {key: escape(str(task[key])) if task[key] is not None else "Unavailable"
                  for key in ("f2p", "native_nop", "native_oracle", "harbor_nop", "harbor_oracle")}
        rows.append(
            f'<tr><th scope="row">{task_id}</th><td>{values["f2p"]}</td>'
            f'<td>{values["native_nop"]} / {values["native_oracle"]}</td>'
            f'<td>{values["harbor_nop"]} / {values["harbor_oracle"]}</td>'
            f'<td>{escape(mutation)}{meter}</td><td>{lint}</td></tr>'
        )
        instruction = (config.TASKS_DIR / task_id / "instruction.md").read_text(encoding="utf-8")
        cards.append(
            f'<details data-task="{task_id} {category}"><summary>{task_id} · {category}</summary>'
            f'<pre tabindex="0">{escape(instruction)}</pre>'
            f'<a href="{REPO}/tree/main/tasks/{task_id}">Task package</a> · '
            f'<a href="{REPO}/tree/main/reports/{task_id}">Archived evidence</a></details>'
        )
    diversity = summary["diversity"]
    schema = json.dumps({
        "@context": "https://schema.org", "@type": "SoftwareSourceCode", "name": "TaskForge AI",
        "alternateName": "TaskForgeAI", "description": DESCRIPTION, "codeRepository": REPO,
        "url": SITE, "programmingLanguage": "Python", "version": __version__,
        "maintainer": {"@type": "Person", "name": "Brajesh Kumar", "url": "https://brajesh31.com"},
    })
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TaskForge AI | Coding task generation and evaluation</title>
<meta name="description" content="{DESCRIPTION}">
<meta property="og:title" content="TaskForge AI">
<meta property="og:description" content="{DESCRIPTION}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE}">
<meta property="og:image" content="{SITE}assets/social.png">
<meta property="og:image:alt" content="TaskForge AI — Generate. Validate. Benchmark. Automate.">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{SITE}">
<link rel="icon" href="assets/logo.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/site.css">
<script type="application/ld+json">{schema}</script>
<script defer src="assets/site.js"></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<nav aria-label="Primary">
<a href="#top"><img alt="" src="assets/logo.svg" width="32" height="32">TaskForge AI</a>
<a href="#architecture">Architecture</a><a href="#docs">Docs</a><a href="#tasks">Tasks</a>
<a href="#benchmark">Benchmark</a><a href="{REPO}">GitHub</a>
<button id="theme" aria-pressed="false" hidden>Dark theme</button>
</nav>
<main id="main" tabindex="-1">
<header id="top">
<h1 class="sr">TaskForge AI</h1>
<div class="hero" role="img" aria-label="TaskForge AI. Generate. Validate. Benchmark. Automate."></div>
<p class="lede">{DESCRIPTION}</p>
</header>
<section aria-labelledby="features"><h2 id="features">Features</h2><div class="grid">
<article class="panel"><h3>Source-grounded tasks</h3><p>Index Click's public API, classes, methods, and extension points at a fixed revision.</p></article>
<article class="panel"><h3>Cached replay</h3><p>Reuse five stored drafts, including their tests and reference patches, without a model request.</p></article>
<article class="panel"><h3>Behavioral checks</h3><p>Compare NOP and oracle runs, verify regression coverage, and measure mutation kills and source overlap.</p></article>
</div></section>
<section id="architecture"><h2>Pipeline architecture</h2><div class="stack">
<details open><summary>Analyze → Plan</summary><p>Parse Click with Python's AST and resolve anchors for the five behavior categories.</p></details>
<details><summary>Generate → Package</summary><p>Replay a cached draft or request a draft from a provider. Build the Harbor environment and use the baseline and solved runs to identify F2P tests.</p></details>
<details><summary>Validate → Benchmark</summary><p>Evaluate regression tests, NOP and oracle rewards, mutations, lint and novelty. Check cross-task diversity, then run Harbor NOP and oracle.</p></details>
</div></section>
<section id="docs"><h2>Installation and CLI</h2>
<p>Use Python 3.11+ for the core CLI. The full benchmark requires Python 3.12+, Git and a running Linux-container Docker engine.</p>
<pre tabindex="0"><code id="install-code">git clone {REPO}.git
cd taskforge-ai
python -m pip install -e '.[harbor]'
taskforge all --backend replay</code></pre>
<button id="copy-install" hidden>Copy commands</button> <span id="copy-status" role="status"></span>
<p>Read the <a href="{REPO}/blob/main/docs/reference.md">CLI and developer guide</a> for command options, configuration, security, and troubleshooting.</p>
</section>
<section id="tasks"><h2>Task explorer</h2>
<label hidden>Filter by task or category <input id="task-search" type="search"></label>
<p id="task-count" role="status"></p><div class="stack">{''.join(cards)}</div></section>
<section id="benchmark"><h2>Benchmark dashboard</h2>
<p>This static dashboard loads results at build time from the archived benchmark reports. GitHub Pages serves this page as HTML and does not execute Python, Docker, Harbor, or models.</p>
<div class="table" tabindex="0" role="region" aria-label="Archived benchmark results">
<table><caption>Archived five-task run · maximum Jaccard {escape(str(diversity["max_jaccard"]))} / {escape(str(diversity["threshold"]))}</caption>
<thead><tr><th scope="col">Task</th><th scope="col">F2P</th><th scope="col">Native NOP / oracle</th><th scope="col">Harbor NOP / oracle</th><th scope="col">Mutation kills</th><th scope="col">Lint</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
<div class="grid"><article class="panel"><h3>Validation</h3><p>NOP must earn 0.0 and the reference patch must earn 1.0. Missing or unexpected regression outcomes reduce the reward to zero.</p></article>
<article class="panel"><h3>Mutation analysis</h3><p>Deterministically sample changes to the solved AST. The target is at least 80% kills.</p></article></div></section>
<section id="releases"><h2>Releases</h2><p>Build version {__version__}. <a href="{REPO}/releases">Release notes and downloads</a>.</p></section>
</main>
<footer><p>TaskForge AI · Maintained by Brajesh Kumar.</p>
<a href="{REPO}/blob/main/LICENSE">License</a> · <a href="{REPO}/blob/main/SECURITY.md">Security</a></footer>
</body>
</html>
"""


def main() -> None:
    summary = json.loads((config.REPORTS_DIR / "summary.json").read_text(encoding="utf-8"))
    out = config.ROOT / "docs" / "index.html"
    write_text(out, render(summary))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
