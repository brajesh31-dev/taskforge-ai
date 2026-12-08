"""Fresh, LF-only git worktrees of the base commit (outside the repo tree)."""

import subprocess
import uuid
from pathlib import Path

from factory import config
from factory.analyze import checkout


def _git(*args, cwd: Path, check=True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *map(str, args)], cwd=cwd, check=check,
                          capture_output=True)


def make_worktree(name: str) -> Path:
    """Create an isolated detached worktree of BASE_COMMIT."""
    repo = checkout()
    _git("config", "core.autocrlf", "false", cwd=repo)
    _git("config", "core.eol", "lf", cwd=repo)
    wt = config.WT_DIR / f"{name}-{uuid.uuid4().hex}"
    wt.parent.mkdir(parents=True, exist_ok=True)
    _git("worktree", "add", "--detach", wt, config.BASE_COMMIT, cwd=repo)
    return wt


def diff_src(wt: Path) -> bytes:
    """Return the solution patch: all changes under src/ as a binary-safe, LF unified diff."""
    _git("add", "-N", "src", cwd=wt)
    res = _git("diff", "--no-color", "--no-ext-diff", "--", "src", cwd=wt)
    return res.stdout.replace(b"\r\n", b"\n")


def remove_worktree(wt: Path) -> None:
    repo = config.CLICK_DIR
    _git("worktree", "remove", "--force", wt, cwd=repo)
