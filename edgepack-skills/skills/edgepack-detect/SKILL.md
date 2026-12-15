---
name: edgepack-detect
description: Inspect this Linux host for Intel Edge Pack support. Reports the CPU/platform, Ubuntu version, running kernel variant, and attached hardware (TSN-capable NIC, IPU camera), plus any blocking issues that would make the host unsupported. Read-only. Use when the user asks "is this system supported by Edge Pack?", "what Intel edge hardware is on this box?", or wants host facts before choosing a profile or installing.
version: 0.1.0
license: "MIT"
metadata:
  author: "Edge Pack Team"
  tags: [edge-pack, intel, detection, ubuntu, hardware]
  languages: [python]
  data-classification: public
---

# Edge Pack Detect

Report the facts about this host that Edge Pack cares about — **read-only**, no
system changes. This is the first step of the Edge Pack workflow; the sibling
skills `edgepack-profiles`, `edgepack-plan`, and `edgepack-install` build on it.

## When to use

- "Is this system supported by Edge Pack?"
- "What Intel edge hardware (TSN NIC, IPU camera) is on this box?"
- "What platform / Ubuntu / kernel does Edge Pack see here?"
- As the preflight before recommending a profile or installing.

## How to use

Run the script and reason over the JSON (never paraphrase or invent facts):

```
python3 {baseDir}/scripts/detect.py            # JSON
python3 {baseDir}/scripts/detect.py --human     # readable table
```

Key fields in the JSON:

- `supported` — false means the host is unsupported; `issues` lists why.
- `platform` — `{key: ptl|wcl|null, display, supported}` (from the CPU model).
- `os` — `{key, display, version_id, supported}` (from `/etc/os-release`).
- `kernel` — `{release, variant: base-standard|base-realtime|null, is_ubuntu}`
  (variant from the running kernel: PREEMPT_RT → realtime).
- `tsn` — `{supported, description, nics}` (Intel I225/I226 family NICs).
- `ipu` — `{present, healthy, description, status}` (Intel IPU on the PCI bus).

## Rules

- Read-only: this skill never installs or changes anything.
- Quote only detected fields. Never invent CPU/OS/kernel/hardware facts.
- If `supported` is false, say so and report the `issues`; do not hand off to an
  install.

## Next steps

- To see which profile/add-ons would be chosen: `edgepack-profiles`.
- To preview the exact packages: `edgepack-plan`.
- To install: `edgepack-install`.

Scripts locate the installer tree automatically (inside the repo, or via
`EDGEPACK_REPO` / `EDGEPACK_INSTALLER_DIR`).
