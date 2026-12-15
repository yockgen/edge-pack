## Description: <br>
Install Intel Edge Pack by auto-detecting the hardware and OS, auto-selecting the best base profile and add-on metapackages, and installing them through the hardened edgepack-installer path. Asks the user only when options are genuinely tied. <br>

This skill is ready for commercial/non-commercial use. <br>

## Owner
Edge Pack Team <br>

### License/Terms of Use: <br>
MIT <br>

## Use Case: <br>
Operators and developers installing Intel Edge Pack platform software (graphics, media, NPU/IPU, TSN, manageability, realtime) on supported Intel Panther Lake / Wildcat Lake systems running Ubuntu 24.04 or 26.04, driven from a coding agent instead of the TUI wizard. <br>

### Deployment Geography for Use: <br>
Global <br>

## Known Risks and Mitigations: <br>
Risk: The install mutates the system (apt, repositories, kernel/driver changes) and requires root. <br>
Mitigation: Read-only detection/resolution by default; apply.sh is dry-run unless --apply is passed; installs run only through the tested edgepack-installer path with HTTPS/keyring enforcement and full logging; tied choices (base standard-vs-realtime, IPU preseed) require explicit confirmation. <br>

## Reference(s): <br>
- [Metapackage vocabulary](references/metapackages.md) <br>
- [Auto-selection decision table](references/selection-rules.md) <br>
- Edge Pack manifest: `edgepack-installer/data/edgepacks-template.yml` <br>
- Edge Pack metadata: `edgepack-metadata/` <br>

## Skill Output: <br>
**Output Type(s):** [JSON detection/resolution/plan, shell install command] <br>
**Output Format:** [JSON on stdout; `--human` for readable summaries] <br>
**Output Parameters:** [1D] <br>
**Other Properties Related to Output:** [None] <br>

## Evaluation Agents Used: <br>
- Claude Code (`claude-code`) <br>
- GitHub Copilot (`github-copilot`) <br>
- Cursor (`cursor`) <br>

## Evaluation Tasks: <br>
Evaluated against the 6 tasks in `evals/evals.json` covering the automated path, read-only preview, capability requests, base ambiguity, IPU confirmation, and unsupported hosts. <br>

## Skill Version(s): <br>
0.1.0 (source: frontmatter) <br>

## Ethical Considerations: <br>
This skill installs vendor platform software on the user's own hardware. It does not collect or transmit personal data. Operators should review the resolved install plan and the Known Risks before applying changes on production systems. <br>
