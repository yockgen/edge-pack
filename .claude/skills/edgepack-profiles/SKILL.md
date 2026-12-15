---
name: edgepack-profiles
description: Recommend the best Intel Edge Pack base profile and add-on metapackages for this host, automatically, from live hardware/OS detection. Picks base-realtime vs base-standard from the running kernel, auto-adds hardware-evident add-ons (TSN), and flags genuinely tied choices (base ambiguity, IPU camera) for confirmation. Read-only — recommends, does not install. Use when the user asks "which Edge Pack profile fits this box?", "what would you install and why?", or wants the selection without installing.
version: 0.1.0
license: "MIT"
metadata:
  author: "Edge Pack Team"
  tags: [edge-pack, intel, profiles, metapackages, selection]
  languages: [python]
  data-classification: public
---

# Edge Pack Profiles

Decide which Edge Pack **base profile** and **add-ons** fit this host — the same
choice the TUI wizard asks a human to click, made automatically from detection.
**Read-only**: this recommends a selection, it does not install. Hand off to
`edgepack-plan` to preview packages or `edgepack-install` to apply.

## When to use

- "Which Edge Pack profile would you install here, and why?"
- "What base + add-ons fit this box? Don't install anything."
- "Would this machine get standard or realtime?"
- Deciding the selection before previewing or installing.

## How to use

```
python3 {baseDir}/scripts/resolve.py                      # JSON
python3 {baseDir}/scripts/resolve.py --want gstreamer      # fold in a requested capability
python3 {baseDir}/scripts/resolve.py --base base-standard  # answer a tied base choice
python3 {baseDir}/scripts/resolve.py --human               # readable summary
```

Read `status`:

- `ready` — `base` + `addons` are decided; `reasons` explains each choice and
  `metapackages` lists what apt would receive.
- `needs_confirmation` — one or more tied choices are in `needs_confirmation`
  (each with `choice`, `question`, `options`, `suggested`). Ask the user only
  those, then re-run with `--base <key>` and/or `--want <addon>`.
- `blocked` — the host is unsupported; report `reasons.blocked`.

## Selection summary

- **Base**: `base-realtime` on a PREEMPT_RT kernel, else `base-standard`,
  constrained to what the platform/OS supports. Ubuntu 24.04 → always
  `base-standard`; Ubuntu 26.04 resolves by kernel and only asks when there is
  no kernel signal.
- **Add-ons from hardware**: a TSN-capable NIC adds `tsn` (unless the base
  bundles it); an IPU camera **proposes** `ipu` (confirm — fixed board/sensor
  preseed).
- **Capability add-ons** (`ffmpeg`, `gstreamer`, `manageability`): only via
  `--want`.

See `references/selection-rules.md` for the full decision table and
`references/metapackages.md` for the metapackage vocabulary.

## Rules

- Read-only: never install from this skill.
- Ask the user ONLY the choices in `needs_confirmation`; automate everything
  else.
- Never invent CPU/OS/kernel/package facts — use the script JSON.
