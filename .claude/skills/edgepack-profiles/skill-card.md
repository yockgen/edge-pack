## Description: <br>
Recommend the best Intel Edge Pack base profile and add-on metapackages for a host from live detection: base-realtime vs base-standard from the kernel, auto-added hardware add-ons (TSN), and confirmation for tied choices (base ambiguity, IPU preseed). Read-only. <br>

This skill is ready for commercial/non-commercial use. <br>

## Owner
Edge Pack Team <br>

### License/Terms of Use: <br>
MIT <br>

## Use Case: <br>
Operators and developers deciding which Edge Pack profile and add-ons fit an Intel Panther Lake / Wildcat Lake system on Ubuntu 24.04 or 26.04, without installing. <br>

### Deployment Geography for Use: <br>
Global <br>

## Known Risks and Mitigations: <br>
Risk: None material — the skill only recommends a selection. <br>
Mitigation: Read-only; no apt, no privilege escalation; tied choices (base standard-vs-realtime, IPU preseed) are surfaced for confirmation rather than decided silently. <br>

## Reference(s): <br>
- [Metapackage vocabulary](references/metapackages.md) <br>
- [Auto-selection decision table](references/selection-rules.md) <br>
- Edge Pack manifest: `edgepack-installer/data/edgepacks-template.yml` <br>

## Skill Output: <br>
**Output Type(s):** [JSON profile/add-on resolution] <br>
**Output Format:** [JSON on stdout; `--human` for a readable summary] <br>
**Output Parameters:** [1D] <br>
**Other Properties Related to Output:** [None] <br>

## Evaluation Agents Used: <br>
- Claude Code (`claude-code`) <br>
- GitHub Copilot (`github-copilot`) <br>
- Cursor (`cursor`) <br>

## Evaluation Tasks: <br>
Evaluated against the tasks in `evals/evals.json` covering recommendation with reasons, capability requests with base ambiguity, and unsupported hosts. <br>

## Skill Version(s): <br>
0.1.0 (source: frontmatter) <br>

## Ethical Considerations: <br>
Reads only local host facts and vendor manifest data; collects and transmits nothing. <br>
