import hashlib
import json
import tomllib

import pytest

from factory import config, plan, site_builder
from factory.assets.grade import grade
from factory.pipeline import produce


@pytest.mark.parametrize("task_id", plan.all_task_ids())
def test_replay_package_and_archived_grading(task_id):
    generation = config.GEN_DIR / task_id
    package = config.TASKS_DIR / task_id
    before = {p.name: hashlib.sha256(p.read_bytes()).digest() for p in generation.iterdir() if p.is_file()}
    produce(task_id, "replay")
    assert before == {p.name: hashlib.sha256(p.read_bytes()).digest() for p in generation.iterdir() if p.is_file()}
    manifest = tomllib.loads((package / "task.toml").read_text())
    assert manifest["metadata"]["base_commit"] == config.BASE_COMMIT
    assert manifest["artifacts"] == ["/app/src"]
    assert manifest["verifier"]["environment_mode"] == "separate"
    assert manifest["agent"]["user"] == "agent"
    tests = package / "tests"
    f2p = json.loads((tests / "fail_to_pass.json").read_text())
    p2p = json.loads((tests / "pass_to_pass.json").read_text())
    assert len(f2p) >= 6 and p2p
    assert not set(f2p) & set(p2p)
    for mode, expected in (("nop", 0), ("oracle", 1)):
        outcomes = config.REPORTS_DIR / task_id / "logs" / f"{mode}_verifier" / "outcomes.json"
        reward, details = grade(json.loads(outcomes.read_text()), f2p, p2p)
        assert reward == expected
        assert details["p2p_bad"] == 0


def test_docs_build_is_current():
    summary = json.loads((config.REPORTS_DIR / "summary.json").read_text())
    rendered = site_builder.render(summary)
    assert "Archived five-task run" in rendered
    assert rendered.count("<meter ") == 5
    assert rendered == (config.ROOT / "docs" / "index.html").read_text(encoding="utf-8")
