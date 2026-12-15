# AGENTS.md — Edge Pack

This repository ships an agent skill for installing Intel Edge Pack. Coding
agents (GitHub Copilot coding agent, Cursor, Claude Code) should use it instead
of hand-writing apt commands.

## Edge Pack install skill

Location: `edgepack-skills/skills/edgepack-install/` (see its `SKILL.md`).

Edge Pack is installed as a small combination of Intel **metapackages**: one
base profile (`intel-edge-base-standard` or `intel-edge-base-realtime`) plus
optional add-ons (`intel-edge-media-ffmpeg`, `intel-edge-media-gst`,
`intel-edge-manageability`, `intel-edge-ipu`, `intel-edge-tsn`). apt expands
them into the real drivers/libraries.

When the user asks to install, set up, or inspect Edge Pack / Intel edge
software on this machine:

1. `python3 edgepack-skills/skills/edgepack-install/scripts/detect.py` — host facts. If `supported` is false, stop and report.
2. `python3 edgepack-skills/skills/edgepack-install/scripts/resolve.py [--want <addon,...>] [--base <key>]` — auto-selects base + add-ons. Honor `status`:
   - `ready`: proceed. `needs_confirmation`: ask only the listed tied options, then re-run. `blocked`: stop.
3. `bash edgepack-skills/skills/edgepack-install/scripts/apply.sh [--apply]` — dry-run by default; `--apply` installs via the hardened `edgepack-installer` path (root required).

Rules:
- Auto-select and auto-install when nothing is tied; ask only for tied options (base standard-vs-realtime on Ubuntu 26.04 with no kernel signal; IPU add-on confirmation).
- Never invent CPU/OS/kernel/package facts — use the script JSON.
- Never run `apply.sh --apply` while `status` is `needs_confirmation`.
- Never call apt directly; the install goes through `edgepack-installer`.
- If scripts cannot find the installer, set `EDGEPACK_REPO` to the edge-pack repo root.
