---
mode: agent
description: Preview exactly which apt packages Intel Edge Pack would install on this host (base, add-ons, included dependencies) and their versions when available, without installing. Read-only.
---

# Preview the Edge Pack install

Show the packages the resolved Edge Pack selection would install, without
changing anything.

1. Run `python3 edgepack-skills/skills/edgepack-plan/scripts/plan.py --human`. If the user named a capability, add `--want <addon,...>`.
2. Report the package `groups` (base, included dependencies, add-ons) and candidate versions where shown.
3. Relay the `notes` honestly — e.g. version info needs the Edge Pack apt repos registered (root); without that, packages are listed but versions are unknown.
4. Install nothing.

If `status` is `needs_confirmation`, note that the preview reflects the
unconfirmed selection; resolve the tied choice first with the
`edgepack-profiles` prompt for an accurate plan. Never invent package names. To
install, use the `edgepack-install` prompt.
