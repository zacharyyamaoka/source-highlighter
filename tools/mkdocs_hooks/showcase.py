"""Publish the hand-built landing page (showcase/) at /showcase/ beside the MkDocs site.

WHY a hook, not a workflow step (package standard, 2026-12-12): .github/workflows/docs.yml is the template's, byte for
byte (PS102), so it cannot copy a second site into the build. The MkDocs build can: after it finishes, this hook
stages the live gallery's files (showcase/lib/, from the checkout and js/node_modules when pnpm can fetch them) and
copies showcase/ into the built site, so the live gallery keeps its relative lib/ paths.
Best effort: a failure to stage the live gallery logs a warning and ships the page without it, never a failed build.
"""

from __future__ import annotations

import logging
import shutil
import subprocess
import sys
from pathlib import Path

log = logging.getLogger("mkdocs.hooks.showcase")
REPO = Path(__file__).resolve().parents[2]
SHOWCASE = REPO / "showcase"


def _stage() -> None:
    node_modules = REPO / "js" / "node_modules"
    if not node_modules.exists():
        pnpm = shutil.which("pnpm") or shutil.which("npx")
        if pnpm is None:
            log.warning("showcase: no pnpm or npx, the live gallery ships without PDF.js")
            return
        command = [pnpm, "--dir", "js", "install", "--frozen-lockfile"] if pnpm.endswith("pnpm") else [pnpm, "--yes", "pnpm@10", "--dir", "js", "install", "--frozen-lockfile"]
        subprocess.run(command, cwd=REPO, check=True, timeout=300, capture_output=True)
    subprocess.run([sys.executable, str(REPO / "scripts" / "build_site.py"), "--stage"], cwd=REPO, check=True, timeout=300, capture_output=True)


def on_post_build(config, **kwargs):
    if not SHOWCASE.is_dir():
        return
    try:
        _stage()
    except Exception as error:  # noqa: BLE001 - best effort, see the module docstring
        log.warning("showcase: could not stage the live gallery (%s); copying the page without it", error)
    target = Path(config["site_dir"]) / "showcase"
    shutil.copytree(SHOWCASE, target, dirs_exist_ok=True)
