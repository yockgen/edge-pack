#!/usr/bin/env python3
# detect.py — emit the Edge Pack host facts as JSON (the TUI Step 1 panel as data).
#
# Reuses the exact detection the installer performs at startup:
#   - tui.cli._check_host_requirements(): platform / OS / kernel checks, TSN &
#     IPU presence, plus the blocking `issues` and informational `warnings`.
#   - edgepack_shared.host.host_kernel_type(): the running kernel variant, which
#     maps directly onto a base-profile key (base-standard / base-realtime).
#
# Never invent device facts: every field below comes from the live host or the
# installer's manifest. If a value is unknown it is reported as null/"Unknown".
#
# Usage:
#   python3 detect.py            # JSON on stdout
#   python3 detect.py --human    # readable summary
#
# SPDX-License-Identifier: MIT

from __future__ import annotations

import json
import sys

import _bootstrap  # noqa: F401  (side effect: puts edgepack_shared / tui on sys.path)

from edgepack_shared.host import (
    host_cpu_model,
    host_kernel_dot_version,
    host_kernel_is_ubuntu,
    host_kernel_release,
    host_kernel_type,
    host_os_dot_version,
    read_os_release,
)
from edgepack_shared.processor import Processor
from tui.cli import _check_host_requirements


def gather(processor: "Processor | None" = None) -> dict:
    """Return the full detection record as a JSON-serializable dict."""
    proc = processor or Processor.load()
    info = _check_host_requirements(proc)

    platform_entry = info.get("platform_entry") or {}
    os_entry = info.get("os_entry") or {}
    os_info = read_os_release()
    kernel_release = host_kernel_release()
    ipu_status = info.get("ipu_status") or {}
    tsn_nics = info.get("tsn_nics") or []

    return {
        "supported": not info.get("issues"),
        "issues": info.get("issues") or [],
        "warnings": info.get("warnings") or [],
        "cpu_model": host_cpu_model() or "Unknown",
        "platform": {
            "key": info.get("platform_key"),
            "display": platform_entry.get("display_name"),
            "supported": info.get("platform_key") is not None,
        },
        "os": {
            "key": info.get("os_key"),
            "display": os_entry.get("display_name"),
            "version_id": os_info.get("VERSION_ID"),
            "dot_version": host_os_dot_version(os_info),
            "supported": info.get("os_key") is not None,
        },
        "kernel": {
            "release": kernel_release or "Unknown",
            "dot_version": host_kernel_dot_version(kernel_release),
            "variant": host_kernel_type(),            # base-standard | base-realtime | null
            "is_ubuntu": host_kernel_is_ubuntu(),
        },
        "tsn": {
            "supported": bool(tsn_nics),
            "description": info.get("tsn_description"),
            "nics": tsn_nics,
        },
        "ipu": {
            "present": bool(ipu_status.get("present")),
            "healthy": bool(ipu_status.get("healthy")),
            "description": info.get("ipu_description"),
            "status": ipu_status,
        },
    }


def _human(d: dict) -> str:
    lines = []
    lines.append(f"CPU model     : {d['cpu_model']}")
    plat = d["platform"]
    lines.append(f"Platform      : {plat['display'] or 'Unrecognized'} ({plat['key'] or 'unsupported'})")
    osd = d["os"]
    lines.append(f"OS            : {osd['display'] or osd['version_id'] or 'Unknown'} ({osd['key'] or 'unsupported'})")
    ker = d["kernel"]
    lines.append(f"Kernel        : {ker['release']} variant={ker['variant'] or 'unknown'} ubuntu={ker['is_ubuntu']}")
    lines.append(f"TSN NIC       : {d['tsn']['description']}")
    lines.append(f"IPU           : {d['ipu']['description']}")
    lines.append(f"Supported     : {d['supported']}")
    if d["issues"]:
        lines.append("Blocking issues:")
        lines.extend(f"  - {i}" for i in d["issues"])
    if d["warnings"]:
        lines.append("Warnings:")
        lines.extend(f"  - {w}" for w in d["warnings"])
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    human = "--human" in argv[1:]
    data = gather()
    if human:
        print(_human(data))
    else:
        json.dump(data, sys.stdout, indent=2)
        sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
