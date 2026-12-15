## Description: <br>
Preview the concrete apt packages Intel Edge Pack would install (base profile, add-ons, included dependencies) and, when the Edge Pack repos are registered, their candidate versions. Read-only dry run. <br>

This skill is ready for commercial/non-commercial use. <br>

## Owner
Edge Pack Team <br>

### License/Terms of Use: <br>
MIT <br>

## Use Case: <br>
Operators and developers reviewing the exact package set Edge Pack would install on an Intel Panther Lake / Wildcat Lake system (Ubuntu 24.04 or 26.04) before applying any changes. <br>

### Deployment Geography for Use: <br>
Global <br>

## Known Risks and Mitigations: <br>
Risk: None material — the skill only previews packages. <br>
Mitigation: Read-only; no apt install, no privilege escalation; version/dependency lookups are best-effort and caveats are reported in 'notes'. <br>

## Reference(s): <br>
- [Metapackage vocabulary](references/metapackages.md) <br>
- Edge Pack manifest: `edgepack-installer/data/edgepacks-template.yml` <br>

## Skill Output: <br>
**Output Type(s):** [JSON package plan] <br>
**Output Format:** [JSON on stdout; `--human` for a readable listing] <br>
**Output Parameters:** [1D] <br>
**Other Properties Related to Output:** [None] <br>

## Evaluation Agents Used: <br>
- Claude Code (`claude-code`) <br>
- GitHub Copilot (`github-copilot`) <br>
- Cursor (`cursor`) <br>

## Evaluation Tasks: <br>
Evaluated against the tasks in `evals/evals.json` covering the dry-run package listing and capability-augmented previews. <br>

## Skill Version(s): <br>
0.1.0 (source: frontmatter) <br>

## Ethical Considerations: <br>
Reads only local host facts and vendor manifest/apt metadata; collects and transmits nothing. <br>
