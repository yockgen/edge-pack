# _bootstrap.py — make edgepack_shared / tui importable from anywhere.
#
# The skill may run from inside the edge-pack repo (scripts sitting next to
# edgepack-installer/) or from a copied-out location such as
# ~/.claude/skills/edgepack-install/scripts/. This module locates the
# installer source tree and prepends it to sys.path, mirroring the sys.path
# insertion that edgepack-installer/tui/main.py does for itself.
#
# Resolution order (first hit wins):
#   1. $EDGEPACK_INSTALLER_DIR            (points directly at edgepack-installer/)
#   2. $EDGEPACK_REPO/edgepack-installer  (points at the repo root)
#   3. walk up from this file's directory looking for edgepack-installer/
#   4. walk up from the current working directory looking for edgepack-installer/
#
# SPDX-License-Identifier: MIT

from __future__ import annotations

import os
import sys


def _is_installer_dir(path: str) -> bool:
    """True when *path* contains both the edgepack_shared package and tui package."""
    return (
        os.path.isdir(os.path.join(path, "edgepack_shared"))
        and os.path.isdir(os.path.join(path, "tui"))
    )


def _walk_up_for_installer(start: str) -> str | None:
    """Search *start* and every parent directory for an edgepack-installer/ tree."""
    current = os.path.abspath(start)
    while True:
        candidate = os.path.join(current, "edgepack-installer")
        if _is_installer_dir(candidate):
            return candidate
        # The directory may itself be the installer tree.
        if _is_installer_dir(current):
            return current
        parent = os.path.dirname(current)
        if parent == current:
            return None
        current = parent


def locate_installer_dir() -> str | None:
    """Return the absolute path to the edgepack-installer source dir, or None."""
    env_dir = os.environ.get("EDGEPACK_INSTALLER_DIR")
    if env_dir and _is_installer_dir(env_dir):
        return os.path.abspath(env_dir)

    env_repo = os.environ.get("EDGEPACK_REPO")
    if env_repo:
        candidate = os.path.join(env_repo, "edgepack-installer")
        if _is_installer_dir(candidate):
            return os.path.abspath(candidate)

    here = os.path.dirname(os.path.abspath(__file__))
    found = _walk_up_for_installer(here)
    if found:
        return found

    return _walk_up_for_installer(os.getcwd())


def ensure_importable() -> str:
    """Insert the installer dir onto sys.path and return it. Raise if not found."""
    installer_dir = locate_installer_dir()
    if not installer_dir:
        raise SystemExit(
            "error: could not locate the edgepack-installer source tree.\n"
            "       Run this skill from inside the edge-pack repository, or set\n"
            "       EDGEPACK_REPO=/path/to/edge-pack (or EDGEPACK_INSTALLER_DIR=\n"
            "       /path/to/edge-pack/edgepack-installer).\n"
            "       The installer is available from the Edge Pack GitHub releases."
        )
    if installer_dir not in sys.path:
        sys.path.insert(0, installer_dir)
    return installer_dir


# Importing this module is enough to make the packages available.
INSTALLER_DIR = ensure_importable()
