"""Central constants and paths. All paths are pathlib-based (Windows-safe)."""

import os
import tempfile
from pathlib import Path

REPO_URL = "https://github.com/pallets/click"
BASE_TAG = "8.5.1"
BASE_COMMIT = "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
LICENSE = "BSD-3-Clause"

PYTHON_IMAGE = "python:3.13-slim"  # digest-pinned later by `factory pin-image`
PYTEST_VERSION = "9.2.0"

PACKAGE_DIR = Path(__file__).resolve().parent
SOURCE_ROOT = PACKAGE_DIR.parent
ROOT = Path(os.environ["TASKFORGE_WORKSPACE"]).expanduser().resolve() if "TASKFORGE_WORKSPACE" in os.environ else (
    SOURCE_ROOT if (SOURCE_ROOT / "pyproject.toml").is_file() else Path.cwd()
)
ASSETS_DIR = PACKAGE_DIR / "assets"
WORK_DIR = ROOT / ".work"
CLICK_DIR = WORK_DIR / "click"
SURFACE_PATH = WORK_DIR / "surface.json"
PLAN_PATH = ROOT / "plan.json"
DOCKER_CTX_DIR = WORK_DIR / "docker"
BASELINE_DIR = WORK_DIR / "baseline"
BASELINE_P2P_PATH = WORK_DIR / "baseline_p2p.json"

BASE_IMAGE_TAG = f"click-task-base:{BASE_TAG}"

PROMPTS_DIR = PACKAGE_DIR / "prompts"
GEN_DIR = ROOT / "generations"
TASKS_DIR = ROOT / "tasks"
REPORTS_DIR = ROOT / "reports"
UPSTREAM_DIR = WORK_DIR / "upstream"
HARBOR_DIR = WORK_DIR / "harbor"
IMAGE_LOCK = WORK_DIR / "image.lock.json"
DEFAULT_IMAGE_LOCK = ASSETS_DIR / "image.lock.json"
# Worktrees live OUTSIDE the repo so the headless model does not discover this repo's CLAUDE.md.
WT_DIR = Path(tempfile.gettempdir()) / "taskforge-ai"
SCHEMA_VERSION = "1.4"
TASK_ORG = "falcon"
