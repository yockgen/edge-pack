---
mode: agent
description: Report whether this host is supported by Intel Edge Pack and which profile/add-ons would be selected, without installing anything.
---

# Check Edge Pack support

Report whether this machine is supported by Intel Edge Pack and what would be
installed, without changing anything.

1. Run `python3 edgepack-skills/skills/edgepack-install/scripts/detect.py --human` for the host facts (platform, OS, kernel variant, TSN NIC, IPU, issues, warnings).
2. Run `python3 edgepack-skills/skills/edgepack-install/scripts/resolve.py --human` to show the auto-selected base profile, add-ons, reasons, and any tied options that would need confirmation.
3. Summarize: is the host supported? Which base + add-ons would be chosen and why? Install nothing.

Quote only detected fields; never invent CPU, OS, kernel, or package facts.
