# Edge Pack auto-selection decision table

This is the logic `scripts/resolve.py` implements. It mirrors what the TUI
would allow (its struck-out radios and disabled add-ons) but decides
automatically from live detection instead of asking the user to click.

## Inputs (from `detect.py`)

- `platform.key` — `ptl` / `wcl` / null
- `os.key` — `ubuntu_noble` / `ubuntu_resolute` / null
- `kernel.variant` — `base-standard` / `base-realtime` / null (from `uname`:
  PREEMPT_RT -> realtime, PREEMPT_DYNAMIC -> standard)
- `tsn.supported` — a TSN-capable Intel NIC (I225/I226 family) is present
- `ipu.present` — an Intel IPU is on the PCI bus
- `issues` — non-empty means the host is unsupported (blocking)

## Base profile

1. `supported = base profiles whose supported_platforms + supported_os_variants match the host`.
2. If the user forced `--base KEY` and it is in `supported`, use it.
3. Else if `kernel.variant` is in `supported`, use it. (This is the normal path.)
4. Else if exactly one base is supported, use it.
5. Else (multiple supported, no kernel signal) -> **ask** (`needs_confirmation`, choice `base`).

Consequences:
- Ubuntu 24.04 -> always `base-standard` (realtime is 26.04-only).
- Ubuntu 26.04 -> `base-realtime` on an RT kernel, `base-standard` on a generic kernel, **ask** if the kernel variant can't be read.

## Add-ons

| Add-on | Rule |
|---|---|
| `tsn` | Auto-add when `tsn.supported` and `tsn` is compatible, UNLESS the chosen base already bundles it (`base-realtime`). |
| `ipu` | When `ipu.present` and `ipu` is compatible (ptl): **ask** (`needs_confirmation`, choice `addon:ipu`) because of the fixed camera board/sensor preseed. `--want ipu` is treated as the confirmation and adds it. |
| `ffmpeg`, `gstreamer`, `manageability` | Never auto-added. Added only via `--want` when the user asks for that capability. |

A `--want` add-on that is incompatible with the host produces a warning (with
the reason from `Processor.addon_compatibility_issues`) and is skipped; an
unknown key produces a warning.

## Status

- `blocked` — `issues` non-empty, or no base supported. Do not install.
- `needs_confirmation` — at least one tied choice. Resolve with `--base` / `--want`, then re-run.
- `ready` — base chosen, nothing tied. `install_command` is populated:
  `edgepack-installer install <base> <addons...>`.
