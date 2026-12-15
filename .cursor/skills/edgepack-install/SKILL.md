---
name: edgepack-install
description: Install Intel Edge Pack on a Linux host by auto-detecting the hardware and OS, auto-selecting the best base profile and add-on metapackages, and installing them. Use when the user wants to install, set up, or configure Edge Pack / Intel edge software (graphics, media, NPU, IPU camera, TSN, manageability, realtime) on this machine, or asks which Edge Pack profile fits this hardware. Asks the user only when options are genuinely tied.
version: 0.1.0
license: "MIT"
metadata:
  author: "Edge Pack Team"
  tags: [edge-pack, intel, apt, installer, ubuntu, metapackages]
  languages: [python, bash]
  data-classification: public
---

# Edge Pack Install

Install Intel Edge Pack the way the TUI wizard does, but automated. Edge Pack groups Intel platform drivers and runtimes (graphics, media, NPU, IPU camera, TSN, manageability, realtime) into a small set of apt **metapackages**. The user's only real choices are a **base profile** and optional **add-ons**; apt dependency resolution expands those umbrella metapackages into the real payload.

This skill detects the host, picks the best metapackage combination automatically, and installs it. It pauses to ask **only** when two or more options are genuinely tied.

> **Related skills (read-only).** This skill owns the **install** action. For the
> individual read-only steps use the siblings: `edgepack-detect` (host support +
> hardware), `edgepack-profiles` (recommend base + add-ons and why),
> `edgepack-plan` (preview packages/versions). This skill internally does its own
> detect + resolve so it still works standalone.

## When to use

- "Install Edge Pack on this machine." / "Set this box up with Intel edge software."
- "Install Edge Pack with media/GStreamer/FFmpeg/manageability/realtime."

(For "which profile fits?", "is this supported?", or "show me what would install
first" without installing, prefer `edgepack-profiles`, `edgepack-detect`, or
`edgepack-plan` respectively.)

## When NOT to use

- Non-Intel or unsupported hardware/OS: the skill will detect this and stop rather than install. Report the reason; do not force an install.
- Flashing, kernel builds, or non-apt provisioning: out of scope.

## Golden rules

- Run the scripts; never invent device facts (CPU SKU, OS version, kernel, TSN/IPU presence, package names). Every fact comes from `detect.py` / `resolve.py` or the user.
- Do not run `apply.sh --apply` while the resolution reports `needs_confirmation`. Settle the tied options first.
- Installing mutates the system and needs root. The actual install always goes through the tested `edgepack-installer` path (repo/key/HTTPS enforcement, debconf preseed, apt streaming, logs) — this skill never calls apt directly.

## Available scripts

| Script | Purpose | Changes system? |
|--------|---------|-----------------|
| `scripts/detect.py` | Host facts as JSON: platform, OS, kernel variant, TSN NIC, IPU, blocking `issues`, `warnings`. | No |
| `scripts/resolve.py` | Auto-selects base + add-ons; emits `status` (`ready`/`needs_confirmation`/`blocked`), chosen `base`, `addons`, `needs_confirmation`, `reasons`, `metapackages`, `install_command`. Accepts `--base <key>` and `--want <addon,...>`. | No |
| `scripts/apply.sh` | Dry-run prints the install command; `--apply` installs via the hardened `edgepack-installer install` path. | With `--apply` |

If the agent runtime supports running scripts, run them directly; otherwise invoke with `python3 {baseDir}/scripts/<script>.py` or `bash {baseDir}/scripts/apply.sh`. Capture JSON to reason over; do not paraphrase numbers from the `--human` text.

Scripts locate the installer automatically (inside the repo, or via `EDGEPACK_REPO` / `EDGEPACK_INSTALLER_DIR`, or an installed `edgepack-installer` binary). See `references/` for the metapackage vocabulary and the full decision table.

## Workflow

1. **Detect.** Run `scripts/detect.py`. If `supported` is false (non-empty `issues`), stop and report why — the host is not supported.
2. **Resolve.** Run `scripts/resolve.py` (add `--want ffmpeg,gstreamer,manageability,realtime` for capabilities the user asked for in words). Read `status`:
   - `ready` -> proceed.
   - `needs_confirmation` -> ask the user ONLY the listed questions, then re-run resolve with `--base <key>` and/or `--want <addon>` (e.g. `--want ipu` to accept the IPU add-on). Repeat until `ready`.
   - `blocked` -> stop and report.
3. **Preview (optional / on request).** Use the `edgepack-plan` skill to show the package groups and versions before installing.
4. **Install.** When `status` is `ready`: if the user asked to install, run `scripts/apply.sh --apply` (passing the same `--base`/`--want`). Otherwise show the dry-run command from `scripts/apply.sh`.
5. **Report.** Summarize what was installed (base + add-ons + metapackages), the log paths, and that a reboot is recommended.

## Automation contract

- No blocking issues AND empty `needs_confirmation` -> install automatically (when the user asked to install). No extra questions.
- Tied options -> ask only those, then automate the rest.
- Tied cases are: (a) multiple base profiles supported with no kernel signal (standard vs realtime on Ubuntu 26.04), and (b) an IPU is present (the `ipu` add-on preseeds a specific GMSL board + sensor, so it is proposed, never auto-added).

## Selection summary

- Base profile: from the running kernel — `base-realtime` for a PREEMPT_RT kernel, `base-standard` otherwise — constrained to what the platform/OS supports. Ubuntu 24.04 always resolves to `base-standard`; Ubuntu 26.04 resolves by kernel and only asks when the signal is absent.
- Add-ons from hardware: a detected TSN-capable NIC adds `tsn` (unless the base already bundles it); a detected IPU proposes `ipu` (confirm).
- Capability add-ons (`ffmpeg`, `gstreamer`, `manageability`) are added only when the user asks.

## Logs and reboot

Installs write `/var/log/edgepack/edgepack-installer-<timestamp>.log` (apt transcript) and `edgepack-packages-<timestamp>.log` (software BOM). A reboot is recommended after a successful install so kernel/driver changes take effect.

## Safety

`detect.py`, `resolve.py`, `plan.py` are read-only. `apply.sh` is dry-run unless `--apply` is passed, requires root (elevates with sudo), and delegates to the installer's hardened path. Review the resolved command before applying.
