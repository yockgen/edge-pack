---
mode: agent
description: Recommend the best Intel Edge Pack base profile and add-on metapackages for this host from live detection, without installing. Asks only when options are tied. Read-only.
---

# Recommend an Edge Pack profile

Report which Edge Pack base profile and add-ons fit this machine and why,
without installing anything.

1. Run `python3 edgepack-skills/skills/edgepack-profiles/scripts/resolve.py --human`. If the user named a capability (media, GStreamer, FFmpeg, manageability), add `--want <addon,...>`.
2. Read `status`:
   - `ready`: report the chosen `base`, `addons`, the `reasons` for each, and the `metapackages`.
   - `needs_confirmation`: present ONLY the listed tied choices (standard vs realtime base; or the IPU add-on and its fixed GMSL board/sensor preseed). Do not pick silently.
   - `blocked`: report the host is unsupported with `reasons.blocked`.
3. Install nothing.

Base selection: `base-realtime` on a PREEMPT_RT kernel, else `base-standard`,
constrained to platform/OS support. A detected TSN NIC adds `tsn`; a detected
IPU proposes `ipu` (confirm). Quote only detected/resolved fields. To install,
use the `edgepack-install` prompt.
