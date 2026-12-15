---
mode: agent
description: Install Intel Edge Pack by auto-detecting hardware and selecting the best base profile and add-on metapackages. Asks only when options are tied.
---

# Install Edge Pack

Install Intel Edge Pack on this machine, mirroring the TUI but automated. Edge
Pack selection is ultimately a small combination of Intel umbrella metapackages
(one base profile + optional add-ons); apt expands them into the real payload.

Use the scripts in `edgepack-skills/skills/edgepack-install/scripts/` as the
source of truth. Never invent CPU, OS, kernel, or package facts.

Steps:

1. Run `python3 edgepack-skills/skills/edgepack-install/scripts/detect.py` and read the JSON. If `supported` is false, stop and report the `issues` — the host is unsupported.
2. Run `python3 edgepack-skills/skills/edgepack-install/scripts/resolve.py`. If the user named a capability (media, GStreamer, FFmpeg, manageability, realtime), add `--want <addon,...>`. Read `status`:
   - `ready`: proceed.
   - `needs_confirmation`: ask the user ONLY the listed questions (standard vs realtime base; or confirm the IPU add-on and its fixed camera board/sensor preseed), then re-run with `--base <key>` and/or `--want ipu`. Repeat until `ready`.
   - `blocked`: stop and report.
3. Optionally preview packages/versions with the `edgepack-plan` prompt (`edgepack-skills/skills/edgepack-plan/scripts/plan.py`).
4. When `status` is `ready` and the user wants to install, run `bash edgepack-skills/skills/edgepack-install/scripts/apply.sh --apply` with the same `--base`/`--want`. Otherwise show the dry-run command (run `apply.sh` without `--apply`).
5. Report the installed base + add-ons + metapackages, the logs under `/var/log/edgepack/`, and that a reboot is recommended.

Rules:
- Do not run `apply.sh --apply` while `status` is `needs_confirmation`.
- The install needs root and runs only through the hardened `edgepack-installer` path; do not call apt directly.
- Set `EDGEPACK_REPO` to the edge-pack repo root if the scripts cannot locate the installer.
