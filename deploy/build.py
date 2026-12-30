"""
Put the agent and a host's own files together in one folder to deploy.

Azure Functions and Foundry Hosted Agents both upload a folder, and expect the
code beside their own entry point. This copies the agent there, so that `app/`
stays the only copy anyone edits.

    python deploy/build.py azure-functions
    python deploy/build.py foundry-hosted-agent

The result is in deploy/build/<host>/, which git ignores. Each run starts again
from an empty folder. Needs `uv` for azure-functions, and nothing else.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

DEPLOY = Path(__file__).resolve().parent
APP = DEPLOY.parent / "app"

#: Where each host expects the agent's code, inside its own folder.
HOSTS = {
    "azure-functions": ".",
    "foundry-hosted-agent": "src/opsagent",
}


def build(host: str) -> Path:
    target = DEPLOY / "build" / host
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(
        DEPLOY / host,
        target,
        ignore=shutil.ignore_patterns("README.md", "__pycache__", ".venv", ".azure"),
    )

    code = target / HOSTS[host]
    for module in sorted(APP.glob("*.py")):
        if (code / module.name).exists():
            raise SystemExit(f"{host} and app/ both have a file named {module.name}")
        shutil.copy2(module, code)

    if host == "azure-functions":
        write_requirements(code / "requirements.txt")
    return target


def write_requirements(path: Path) -> None:
    """Add the versions in app/uv.lock to what the host itself needs."""
    locked = subprocess.run(
        ["uv", "export", "--locked", "--no-dev", "--no-hashes", "--no-header", "--no-annotate"],
        cwd=APP,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    path.write_text(path.read_text() + "\n# From app/uv.lock\n" + locked)


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in HOSTS:
        raise SystemExit(f"usage: python deploy/build.py [{' | '.join(HOSTS)}]")
    print(build(sys.argv[1]))
