## Description: <br>
Inspect a Linux host for Intel Edge Pack support: CPU/platform, Ubuntu version, running kernel variant, TSN-capable NIC, and IPU camera, plus any blocking issues. Read-only. <br>

This skill is ready for commercial/non-commercial use. <br>

## Owner
Edge Pack Team <br>

### License/Terms of Use: <br>
MIT <br>

## Use Case: <br>
Operators and developers checking whether an Intel Panther Lake / Wildcat Lake system on Ubuntu 24.04 or 26.04 is supported by Edge Pack, and what hardware is present, before choosing a profile or installing. <br>

### Deployment Geography for Use: <br>
Global <br>

## Known Risks and Mitigations: <br>
Risk: None material — the skill only reads host facts. <br>
Mitigation: Read-only; no apt, no privilege escalation, no system changes. <br>

## Reference(s): <br>
- Edge Pack manifest: `edgepack-installer/data/edgepacks-template.yml` <br>
- Host detection: `edgepack-installer/edgepack_shared/host.py` <br>

## Skill Output: <br>
**Output Type(s):** [JSON host detection] <br>
**Output Format:** [JSON on stdout; `--human` for a readable table] <br>
**Output Parameters:** [1D] <br>
**Other Properties Related to Output:** [None] <br>

## Evaluation Agents Used: <br>
- Claude Code (`claude-code`) <br>
- GitHub Copilot (`github-copilot`) <br>
- Cursor (`cursor`) <br>

## Evaluation Tasks: <br>
Evaluated against the tasks in `evals/evals.json` covering support checks and hardware inventory. <br>

## Skill Version(s): <br>
0.1.0 (source: frontmatter) <br>

## Ethical Considerations: <br>
Reads only local host facts; collects and transmits nothing. <br>
