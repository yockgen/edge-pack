#!/usr/bin/env python3
# plan.py — preview what the resolved selection would install (TUI Step 3 as data).
#
# Expands the resolved base + add-on profile keys into concrete apt package
# groups and, best-effort, their installed/candidate versions and the base
# profile's direct dependency closure. Version/closure lookups need the Edge
# Pack apt repositories registered (root); when that is unavailable the preview
# still lists the packages and marks versions unknown. This script never
# changes the system.
#
# Usage:
#   python3 plan.py                    # preview the auto-resolved selection
#   python3 plan.py --want ffmpeg      # preview with requested add-ons folded in
#   python3 plan.py --human
#
# SPDX-License-Identifier: MIT

from __future__ import annotations

import json
import sys

import _bootstrap  # noqa: F401

import resolve as resolve_mod
from edgepack_shared.processor import Processor
from tui.package_logic import build_pkg_entries, split_base_and_addons


def _safe_versions(names: list[str]) -> dict:
    """Best-effort installed/candidate lookup; empty dict if apt is unavailable."""
    if not names:
        return {}
    try:
        from edgepack_shared.package_status import query_package_status
        return query_package_status(names)
    except Exception:
        return {}


def _safe_dependencies(base_pkgs: list[str]) -> tuple[list[str], str]:
    """Best-effort direct-dependency closure; ([], reason) if unavailable."""
    if not base_pkgs:
        return [], "no base packages"
    try:
        from edgepack_shared.install_logic import direct_dependencies
        ok, resolved = direct_dependencies(base_pkgs)
        if ok:
            return resolved, "ok"
        return [], "resolver reported failure (repos may not be registered)"
    except Exception as exc:  # noqa: BLE001
        return [], f"unavailable ({type(exc).__name__})"


def build_plan(want: list[str] | None = None) -> dict:
    proc = Processor.load()
    r = resolve_mod.resolve(proc, want=want)

    if r["status"] == "blocked" or not r["base"]:
        return {
            "status": r["status"],
            "resolution": r,
            "groups": {"base": [], "addons": [], "included_deps": []},
            "package_status": {},
            "notes": ["Nothing to preview: " + (r["reasons"].get("blocked") or "selection not resolved")],
        }

    platform_key = r["detection"]["platform"]["key"]
    os_key = r["detection"]["os"]["key"]

    entries = build_pkg_entries(proc, r["base"], list(r["addons"]), platform_key, os_key)
    base_pkgs, addon_pkgs = split_base_and_addons(entries)

    included_deps, dep_note = _safe_dependencies(base_pkgs)
    # Dependencies the user also selected as add-ons are shown under add-ons.
    selected = set(base_pkgs) | set(addon_pkgs)
    included_deps = [n for n in included_deps if n not in selected]

    status = _safe_versions(base_pkgs + addon_pkgs + included_deps)

    notes = []
    if not status:
        notes.append("Version info unavailable (needs the Edge Pack apt repos registered; run as root).")
    if dep_note != "ok":
        notes.append(f"Included-dependencies list {dep_note}.")

    return {
        "status": r["status"],
        "resolution": {k: r[k] for k in ("status", "base", "addons", "needs_confirmation", "install_command")},
        "groups": {
            "base": base_pkgs,
            "addons": addon_pkgs,
            "included_deps": included_deps,
        },
        "package_status": status,
        "notes": notes,
    }


def _state_of(status: dict, name: str) -> str:
    return (status.get(name) or {}).get("state") or "unknown"


def _human(p: dict) -> str:
    lines = [f"Status      : {p['status']}"]
    res = p["resolution"]
    lines.append(f"Base        : {res['base']}")
    lines.append(f"Add-ons     : {', '.join(res['addons']) or '(none)'}")
    status = p["package_status"]
    for title, key in (("Base profile", "base"), ("Included with profile", "included_deps"), ("Optional add-ons", "addons")):
        pkgs = p["groups"][key]
        if not pkgs:
            continue
        lines.append(f"\n{title}:")
        for name in pkgs:
            info = status.get(name) or {}
            ver = info.get("candidate") or "?"
            lines.append(f"  - {name}  [{_state_of(status, name)}]  {ver}")
    if p["notes"]:
        lines.append("\nNotes:")
        lines.extend(f"  - {n}" for n in p["notes"])
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    want = resolve_mod._parse_want(argv)
    human = "--human" in argv[1:]
    p = build_plan(want=want)
    if human:
        print(_human(p))
    else:
        json.dump(p, sys.stdout, indent=2)
        sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
