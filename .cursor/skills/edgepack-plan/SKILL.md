---
name: edgepack-plan
description: Preview exactly what Intel Edge Pack would install on this host before anything changes — the concrete apt package groups (base profile, add-ons, included dependencies) and, when the Edge Pack repos are registered, their candidate versions. Read-only. Use when the user asks "show me what Edge Pack would install", "what packages/versions will I get", or wants a dry-run package list before installing.
version: 0.1.0
license: "MIT"
metadata:
  author: "Edge Pack Team"
  tags: [edge-pack, intel, plan, preview, apt, metapackages]
  languages: [python]
  data-classification: public
---

# Edge Pack Plan

Preview the packages the resolved Edge Pack selection would install — the TUI's
"review" step as data. **Read-only**: it lists packages and (best-effort)
versions, and changes nothing. To actually install, hand off to
`edgepack-install`.

## When to use

- "Show me what Edge Pack would install before doing anything."
- "What packages/versions will this box get?"
- A dry-run package list prior to installing.

## How to use

```
python3 {baseDir}/scripts/plan.py              # JSON
python3 {baseDir}/scripts/plan.py --want ffmpeg  # preview with a requested add-on
python3 {baseDir}/scripts/plan.py --human        # readable listing
```

The plan auto-resolves the selection first (same logic as `edgepack-profiles`),
then expands it. Key fields:

- `status` — `ready` / `needs_confirmation` / `blocked` (from resolution).
- `groups` — `{base, addons, included_deps}`: concrete package name lists.
- `package_status` — per-package installed/candidate versions **when available**.
- `notes` — caveats, e.g. version info needs the Edge Pack apt repos registered
  (root); without that, packages are still listed but versions are unknown.

## Rules

- Read-only: never install from this skill.
- If `status` is `needs_confirmation`, the preview reflects the current
  (unconfirmed) selection — resolve the tied choice first (see
  `edgepack-profiles`) for an accurate plan.
- Version/dependency lookups are best-effort; report `notes` honestly rather
  than implying versions are known when they aren't.
- Never invent package names — they come from the resolver/manifest.

See `references/metapackages.md` for the metapackage vocabulary.
