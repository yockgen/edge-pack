#!/usr/bin/env python3
# resolve.py — auto-select the best Edge Pack metapackage combination.
#
# This is the "brain" that replaces the TUI's manual click-through. Given the
# live host facts from detect.py and the installer's compatibility rules
# (Processor), it decides:
#
#   base profile  : from the running kernel variant (base-standard vs
#                   base-realtime), falling back to the single supported option.
#   add-ons       : hardware-evident ones (TSN NIC -> tsn) are auto-added;
#                   capability add-ons are added only when explicitly requested
#                   via --want.
#
# It asks the user (via a non-empty needs_confirmation list) only when options
# are genuinely tied:
#   - two base profiles are supported and the kernel signal can't disambiguate.
#   - an IPU is present: the ipu add-on preseeds a specific GMSL board + sensor,
#     so it is proposed but never auto-installed.
#
# Output JSON:
#   { status, base, addons, needs_confirmation, warnings, reasons,
#     metapackages, install_command, detection }
# status is one of: ready | needs_confirmation | blocked
#
# Usage:
#   python3 resolve.py                       # auto-resolve, JSON
#   python3 resolve.py --want ffmpeg,gst     # also fold in requested add-ons
#   python3 resolve.py --human               # readable summary
#
# SPDX-License-Identifier: MIT

from __future__ import annotations

import json
import sys

import _bootstrap  # noqa: F401

import detect
from edgepack_shared.processor import Processor

# Add-ons that correspond to a detectable piece of hardware. Everything else
# (ffmpeg, gstreamer, manageability) is a capability the user opts into.
_HARDWARE_ADDONS = ("tsn", "ipu")


def _parse_want(argv: list[str]) -> list[str]:
    want: list[str] = []
    args = argv[1:]
    for i, arg in enumerate(args):
        if arg == "--want" and i + 1 < len(args):
            want.extend(x.strip() for x in args[i + 1].split(",") if x.strip())
        elif arg.startswith("--want="):
            want.extend(x.strip() for x in arg[len("--want="):].split(",") if x.strip())
    return want


def _parse_base(argv: list[str]) -> str | None:
    args = argv[1:]
    for i, arg in enumerate(args):
        if arg == "--base" and i + 1 < len(args):
            return args[i + 1].strip()
        if arg.startswith("--base="):
            return arg[len("--base="):].strip()
    return None


def resolve(
    processor: "Processor | None" = None,
    want: list[str] | None = None,
    base_choice: str | None = None,
) -> dict:
    proc = processor or Processor.load()
    want = list(want or [])
    d = detect.gather(proc)

    reasons: dict[str, str] = {}
    warnings: list[str] = list(d["warnings"])
    needs_confirmation: list[dict] = []

    platform_key = d["platform"]["key"]
    os_key = d["os"]["key"]

    # --- Blocking: unsupported host (mirror the TUI's Exit-only modal) ---
    if d["issues"]:
        return {
            "status": "blocked",
            "base": None,
            "addons": [],
            "needs_confirmation": [],
            "warnings": warnings,
            "reasons": {"blocked": "; ".join(d["issues"])},
            "metapackages": [],
            "install_command": None,
            "detection": d,
        }

    # --- Base profile selection ---
    supported_bases = [
        (key, label)
        for key, label, ok in proc.base_profiles_for_platform(platform_key, os_key)
        if ok
    ]
    supported_keys = [k for k, _ in supported_bases]

    base: str | None = None
    kv = d["kernel"]["variant"]  # base-standard | base-realtime | None

    if not supported_keys:
        return {
            "status": "blocked",
            "base": None,
            "addons": [],
            "needs_confirmation": [],
            "warnings": warnings,
            "reasons": {"blocked": "no base profile is supported on this platform/OS"},
            "metapackages": [],
            "install_command": None,
            "detection": d,
        }

    if base_choice and base_choice in supported_keys:
        base = base_choice
        reasons["base"] = f"base profile '{base_choice}' chosen explicitly"
    elif base_choice and base_choice not in supported_keys:
        warnings.append(
            f"requested base '{base_choice}' is not supported here "
            f"(supported: {', '.join(supported_keys)}); auto-selecting instead"
        )

    if base is not None:
        pass  # explicit choice already applied
    elif kv in supported_keys:
        base = kv
        reasons["base"] = f"running kernel is '{kv}', matched to that base profile"
    elif len(supported_keys) == 1:
        base = supported_keys[0]
        reasons["base"] = f"only one base profile supported here: {base}"
        if kv and kv not in supported_keys:
            warnings.append(
                f"running kernel suggests '{kv}' but it is not available on this OS; "
                f"using {base}"
            )
    else:
        # Multiple supported, no usable kernel signal -> tied, ask the user.
        needs_confirmation.append({
            "choice": "base",
            "question": "Multiple base profiles are supported and the kernel does not indicate which to use.",
            "options": supported_keys,
            "suggested": "base-standard" if "base-standard" in supported_keys else supported_keys[0],
        })
        reasons["base"] = "tied: multiple supported base profiles, no kernel signal"

    # --- Add-on selection ---
    addons: list[str] = []
    compatible: dict[str, dict] = {}
    if base:
        compatible = dict(proc.compatible_profiles(base, platform_key, os_key))

        # TSN: auto-add when a capable NIC is present, unless the base bundles it.
        if d["tsn"]["supported"] and "tsn" in compatible:
            tsn_entry = compatible["tsn"] or {}
            included_in = tsn_entry.get("included_in_base_profiles") or []
            if base in included_in:
                reasons["tsn"] = f"TSN NIC detected; already included in {base}"
            else:
                addons.append("tsn")
                reasons["tsn"] = "TSN-capable NIC detected; added tsn add-on"

        # IPU: present -> propose but confirm (fixed camera board/sensor preseed).
        # If the user explicitly asked for ipu (--want ipu) that IS the
        # confirmation, so it is added below instead of being gated here.
        if d["ipu"]["present"] and "ipu" in compatible and "ipu" not in want:
            needs_confirmation.append({
                "choice": "addon:ipu",
                "question": (
                    "An IPU was detected. The ipu add-on preseeds a specific GMSL "
                    "board (max96724-cexd-intrbl) and sensor (d3_isx031). Add it with "
                    "that configuration?"
                ),
                "options": ["add-ipu", "skip-ipu"],
                "suggested": "add-ipu",
            })
            reasons["ipu"] = "IPU present; proposed ipu add-on (needs confirmation due to preseed)"

    # --- Explicitly requested capability add-ons (--want) ---
    for key in want:
        if key in addons:
            continue
        if base and key in compatible:
            addons.append(key)
            reasons[key] = "requested and compatible"
        else:
            # Known add-on but incompatible, or unknown key.
            issues = proc.addon_compatibility_issues(key, platform_key, os_key) if base else []
            if issues:
                warnings.append(f"requested add-on '{key}' is not compatible: {'; '.join(issues)}")
            elif key not in (proc.section("profiles") or {}):
                warnings.append(f"requested add-on '{key}' is not a known Edge Pack add-on")
            else:
                warnings.append(f"requested add-on '{key}' is not available for this base/platform/OS")

    # --- Expand to metapackage names (what the TUI ultimately hands apt) ---
    metapackages: list[str] = []
    if base:
        metapackages.extend(proc.profile_packages(base, platform_key, os_key))
        for key in addons:
            metapackages.extend(proc.addon_packages(key, platform_key, os_key))

    # --- Status + install command ---
    if needs_confirmation:
        status = "needs_confirmation"
        install_command = None
    elif base:
        status = "ready"
        install_command = ["edgepack-installer", "install", base, *addons]
    else:
        status = "blocked"
        install_command = None

    return {
        "status": status,
        "base": base,
        "addons": addons,
        "needs_confirmation": needs_confirmation,
        "warnings": warnings,
        "reasons": reasons,
        "metapackages": metapackages,
        "install_command": install_command,
        "detection": d,
    }


def _human(r: dict) -> str:
    lines = [f"Status            : {r['status']}"]
    lines.append(f"Base profile      : {r['base'] or '(undecided)'}")
    lines.append(f"Add-ons           : {', '.join(r['addons']) or '(none)'}")
    lines.append(f"Metapackages      : {', '.join(r['metapackages']) or '(none)'}")
    if r["install_command"]:
        lines.append(f"Install command   : {' '.join(r['install_command'])}")
    if r["reasons"]:
        lines.append("Reasons:")
        lines.extend(f"  - {k}: {v}" for k, v in r["reasons"].items())
    if r["needs_confirmation"]:
        lines.append("Needs confirmation:")
        for c in r["needs_confirmation"]:
            lines.append(f"  - [{c['choice']}] {c['question']}")
            lines.append(f"      options: {', '.join(c['options'])} (suggested: {c['suggested']})")
    if r["warnings"]:
        lines.append("Warnings:")
        lines.extend(f"  - {w}" for w in r["warnings"])
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    want = _parse_want(argv)
    base_choice = _parse_base(argv)
    human = "--human" in argv[1:]
    result = resolve(want=want, base_choice=base_choice)
    if human:
        print(_human(result))
    else:
        json.dump(result, sys.stdout, indent=2)
        sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
