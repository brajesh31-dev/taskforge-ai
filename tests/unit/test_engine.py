import argparse
import ast

import pytest

from factory import cli, config, plan, taxonomy
from factory.analyze import build_surface
from factory.assets.grade import grade
from factory.diversity import _enclosing, _name_for, jaccard
from factory.mutation import generate_mutants


def test_ast_surface_and_plan_anchor(tmp_path):
    (tmp_path / "__init__.py").write_text("from .core import Command as Command\n")
    (tmp_path / "core.py").write_text("class Command:\n    async def invoke(self, *, flag=True):\n        pass\n")
    surface = build_surface(tmp_path)
    assert surface["base_commit"] == config.BASE_COMMIT
    assert surface["public_api"] == [{"name": "Command", "module": "core"}]
    assert surface["extension_points"]["Command"]["methods"]["invoke"]["args"] == ["self", "flag"]
    assert plan._resolve_anchor(surface, "src/click/core.py", "Command.invoke")["symbol"] == "Command.invoke"
    with pytest.raises(SystemExit, match="method not found"):
        plan._resolve_anchor(surface, "src/click/core.py", "Command.missing")


@pytest.mark.parametrize("task_id", ["../tasks", "_faulty/../outside", "a\\b", "a:b", "/absolute"])
def test_task_paths_reject_traversal(task_id):
    with pytest.raises(ValueError, match="invalid task ID"):
        plan.validate_task_id(task_id)


def test_plan_matches_taxonomy():
    tasks = [plan.get_task(task_id) for task_id in plan.all_task_ids()]
    assert sorted(task.category for task in tasks) == sorted(taxonomy.CATEGORIES)
    assert len({task.id for task in tasks}) == len(tasks)
    assert all(task.anchors and task.identifiers for task in tasks)


def test_grade_fails_closed_for_missing_regression():
    assert grade({"a": "passed"}, ["a", "b"], ["regression"])[0] == 0.0
    assert grade({"a": "passed", "regression": "passed"}, ["a", "b"], ["regression"])[0] == 0.5
    assert grade({}, [], [])[0] == 0.0


def test_mutations_are_deterministic(tmp_path):
    (tmp_path / "code.py").write_text("def f(x):\n    if x > 0:\n        return True\n    return False\n")
    args = (tmp_path, {"code.py": {2, 3, 4}}, 3)
    first, count = generate_mutants(*args)
    assert len(first) == 3 <= count
    assert (first, count) == generate_mutants(*args)
    for mutant in first:
        compile(mutant["source"], "code.py", "exec")


def test_diversity_tracks_nested_symbols():
    spans = _enclosing(ast.parse("class C:\n    def f(self):\n        pass\n"))
    assert _name_for(spans, 3) == "C.f"
    assert jaccard({"a", "b"}, {"a", "c"}) == pytest.approx(1 / 3)
    assert jaccard(set(), set()) == 0


def test_cli_dispatch(monkeypatch):
    received = []

    def dispatch(args):
        assert isinstance(args, argparse.Namespace)
        received.append((args.task_id, args.backend))
        return 0

    monkeypatch.setattr(cli, "dispatch", dispatch)
    assert cli.main(["generate", "group-command-aliases", "--backend", "replay"]) == 0
    assert received == [("group-command-aliases", "replay")]


def test_successful_unvalidated_draft(monkeypatch, tmp_path):
    from factory import pipeline

    monkeypatch.setattr(config, "GEN_DIR", tmp_path)
    monkeypatch.setattr(pipeline, "generate_once", lambda *_: {"models_used": ["mock"]})
    result = pipeline.produce("group-command-aliases", "anthropic", do_validate=False)
    assert result["final_ok"] is True
    assert result["attempts"] == 1
