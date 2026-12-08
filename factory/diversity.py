"""Diversity check: unique category per task + pairwise Jaccard of touched (file, function) sets <= 0.5."""

import ast
import itertools
import re
import subprocess

from factory import config
from factory.plan import all_task_ids, get_task
from factory.util import write_json
from factory.worktree import make_worktree, remove_worktree

MAX_JACCARD = 0.5


def _changed_lines(patch: str) -> dict:
    """{path: (removed old-line numbers, added new-line numbers)}."""
    result: dict = {}
    cur = None
    old = new = 0
    for line in patch.splitlines():
        if line.startswith("+++ "):
            cur = line[6:] if line.startswith("+++ b/") else None
            if cur:
                result.setdefault(cur, (set(), set()))
        elif line.startswith("@@"):
            m = re.match(r"@@ -(\d+)(?:,\d+)? \+(\d+)", line)
            old, new = int(m.group(1)), int(m.group(2))
        elif cur and line.startswith("+"):
            result[cur][1].add(new)
            new += 1
        elif cur and line.startswith("-") and not line.startswith("---"):
            result[cur][0].add(old)
            old += 1
        elif cur and line.startswith(" "):
            old += 1
            new += 1
    return result


def _enclosing(tree: ast.AST) -> list:
    """[(start, end, qualified name)] for every class/function, outermost first."""
    spans = []

    def visit(node, prefix):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                name = f"{prefix}{child.name}"
                start = min([child.lineno] + [d.lineno for d in child.decorator_list])
                spans.append((start, child.end_lineno, name))
                visit(child, name + ".")
            else:
                visit(child, prefix)

    visit(tree, "")
    return spans


def _name_for(spans: list, line: int) -> str:
    best = None
    for start, end, name in spans:
        if start <= line <= end and (best is None or end - start < best[1] - best[0]):
            best = (start, end, name)
    return best[2] if best else "<module>"


def touched_set(task_id: str) -> set:
    spec = get_task(task_id)
    patch_path = config.TASKS_DIR / task_id / "solution" / "solution.patch"
    changed = _changed_lines(patch_path.read_text(encoding="utf-8"))
    wt = make_worktree(f"div-{spec.id}")
    try:
        subprocess.run(["git", "apply", "--check", str(patch_path)], cwd=wt, check=True)
        out = set()
        for rel, (removed, _) in changed.items():
            if removed:
                spans = _enclosing(ast.parse((wt / rel).read_text(encoding="utf-8")))
                out.update((rel, _name_for(spans, line)) for line in removed)
        subprocess.run(["git", "apply", str(patch_path)], cwd=wt, check=True)
        for rel, (_, added) in changed.items():
            if added:
                spans = _enclosing(ast.parse((wt / rel).read_text(encoding="utf-8")))
                out.update((rel, _name_for(spans, line)) for line in added)
        return out
    finally:
        remove_worktree(wt)


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if (a | b) else 0.0


def check_diversity(task_ids: list | None = None) -> dict:
    ids = task_ids or all_task_ids()
    cats = {t: get_task(t).category for t in ids}
    touched = {t: touched_set(t) for t in ids}
    pairs = []
    for a, b in itertools.combinations(ids, 2):
        shared = sorted(touched[a] & touched[b])
        pairs.append({"a": a, "b": b, "jaccard": jaccard(touched[a], touched[b]),
                      "shared": [list(s) for s in shared]})
    unique_cats = len(set(cats.values())) == len(ids)
    max_j = max((p["jaccard"] for p in pairs), default=0.0)
    report = {
        "ok": unique_cats and max_j <= MAX_JACCARD,
        "unique_categories": unique_cats, "categories": cats,
        "max_jaccard": max_j, "threshold": MAX_JACCARD, "pairs": pairs,
        "touched": {t: sorted(list(s) for s in v) for t, v in touched.items()},
    }
    write_json(config.REPORTS_DIR / "diversity.json", report)
    print(f"diversity: unique_categories={unique_cats} max_jaccard={max_j} ok={report['ok']}")
    return report
