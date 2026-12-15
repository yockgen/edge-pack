---
mode: agent
description: Report whether this host is supported by Intel Edge Pack and what Intel edge hardware is present, without installing or selecting anything. Read-only.
---

# Check Edge Pack support

Report whether this machine is supported by Intel Edge Pack and what hardware is
present, without changing anything.

1. Run `python3 edgepack-skills/skills/edgepack-detect/scripts/detect.py --human` for the host facts (platform, OS, kernel variant, TSN NIC, IPU, issues, warnings).
2. Summarize: is the host supported (`supported` true/false)? If false, list the `issues`. What platform/OS/kernel and TSN/IPU hardware were detected?

Quote only detected fields; never invent CPU, OS, kernel, or hardware facts.
Install nothing. To see which profile would be chosen, use the
`edgepack-profiles` prompt; to preview packages, use `edgepack-plan`.
