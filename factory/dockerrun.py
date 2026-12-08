"""Thin Docker helpers shared by package/validate."""

import subprocess
import uuid
from pathlib import Path

from factory import config
from factory.util import run

FACTORY_MOUNT = "/factory"


def task_image_tag(task_id: str) -> str:
    return "click-task-env:" + task_id.replace("/", "-").lstrip("_")


def build_task_image(task_dir: Path, task_id: str) -> str:
    """Build exactly the image Harbor would build: tasks/<id>/environment/Dockerfile."""
    tag = task_image_tag(task_id)
    run(["docker", "build", "-q", "-t", tag, task_dir / "environment"], timeout=900)
    return tag


def docker_run(tag: str, cmd: list, *, mounts=(), env=None, log_path: Path | None = None,
               timeout: int = 900) -> int:
    """Run `cmd` in a throw-away container. mounts: (host_path, container_path, read_only)."""
    name = f"taskforge-{uuid.uuid4().hex}"
    args = ["docker", "run", "--rm", "--name", name, "--network=none", "--cap-drop=ALL",
            "--cap-add=DAC_OVERRIDE",
            "--security-opt=no-new-privileges", "-w", "/app"]
    for host, cont, ro in mounts:
        args += ["-v", f"{host}:{cont}" + (":ro" if ro else "")]
    for k, v in (env or {}).items():
        args += ["-e", f"{k}={v}"]
    try:
        return run([*args, tag, *cmd], check=False, log_path=log_path, timeout=timeout)
    except (subprocess.TimeoutExpired, KeyboardInterrupt):
        run(["docker", "rm", "-f", name], check=False, timeout=30)
        raise


def assets_mount():
    return (config.ASSETS_DIR, FACTORY_MOUNT, True)
