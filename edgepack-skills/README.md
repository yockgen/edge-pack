# Edge Pack Agent Skills

A set of agent skills that install and inspect [Intel Edge Pack](../README.md)
the way the TUI wizard does, but automated: detect the hardware and OS,
auto-select the best base profile and add-on metapackages, and install them.
They pause to ask the user only when options are genuinely tied.

Modeled on [NVIDIA-AI-IOT/jetson-device-skills](https://github.com/NVIDIA-AI-IOT/jetson-device-skills).
They reuse the installer's tested logic (`edgepack-installer/edgepack_shared` and
the `edgepack-installer install` path) rather than reimplementing apt, repo, or
key handling.

## The four skills

| Skill | Purpose | Changes system? |
|---|---|---|
| `edgepack-detect` | Host facts + support check. | No |
| `edgepack-profiles` | Recommend base profile + add-ons and why. | No |
| `edgepack-plan` | Preview the exact apt packages/versions. | No |
| `edgepack-install` | Detect + resolve + install via the hardened path. | Yes |

The read-only skills are composable preflight steps; `edgepack-install` also
runs its own detect + resolve so it works standalone.

## Three tool versions

The single source of truth lives in `skills/` and `copilot/`. For clone-and-go,
the skills are **also committed** into the dirs each tool reads from, so opening
this repo is enough — no install step:

| Tool | Format | Committed in repo at |
|---|---|---|
| Claude Code | Skills (`SKILL.md` + scripts) | `<repo>/.claude/skills/edgepack-*/` |
| Cursor | Skills (same format) | `<repo>/.cursor/skills/edgepack-*/` |
| GitHub Copilot | Prompt files + `AGENTS.md` | `<repo>/.github/prompts/*.prompt.md` + `<repo>/AGENTS.md` |

Claude Code and Cursor share the same skill artifacts (both read `SKILL.md`).
GitHub Copilot has no skills directory, so it gets one
`.github/prompts/edgepack-*.prompt.md` per skill plus a repo-root `AGENTS.md`.

`install.sh` is only needed to deploy the skills **outside** this repo — e.g.
user-level `~/.claude/skills` / `~/.cursor/skills`, or into another project.

## Layout

```text
edgepack-skills/
  install.sh
  README.md
  skills/                       # the skills (Claude Code + Cursor)
    edgepack-detect/    SKILL.md scripts/ evals/ skill-card.md
    edgepack-profiles/  SKILL.md scripts/ references/ evals/ skill-card.md
    edgepack-plan/      SKILL.md scripts/ references/ evals/ skill-card.md
    edgepack-install/   SKILL.md scripts/ references/ evals/ skill-card.md
  copilot/                      # the GitHub Copilot version
    prompts/edgepack-{detect,profiles,plan,install}.prompt.md
    AGENTS.md
```

Scripts are self-contained per skill (each carries the ones it needs:
`detect.py`, `resolve.py`, `plan.py`, `apply.sh`, `common.sh`, `_bootstrap.py`).

## Install (optional — only for use outside this repo)

Inside this repo nothing needs installing; the skill is committed in
`.claude/`, `.cursor/`, and `.github/`. Use `install.sh` only to deploy it
elsewhere:

```bash
# User-level Claude Code + Cursor, plus Copilot files in this repo:
edgepack-skills/install.sh

# Only selected tools:
edgepack-skills/install.sh --targets claude,cursor
edgepack-skills/install.sh --targets copilot --project .

# Project-local skills for a specific repo, copies instead of symlinks:
edgepack-skills/install.sh --copy --project /path/to/repo \
  --targets claude-project,cursor-project,copilot
```

Restart Claude Code / Cursor (or start a new chat) to pick up the skills. In
GitHub Copilot Chat, run `/edgepack-detect`, `/edgepack-profiles`,
`/edgepack-plan`, or `/edgepack-install`.

## What the agent does (install flow)

1. `detect.py` — host facts as JSON (platform, OS, kernel variant, TSN NIC, IPU, blocking `issues`).
2. `resolve.py` — auto-selects base + add-ons; emits `ready` / `needs_confirmation` / `blocked`.
3. `plan.py` — optional preview of packages and versions (`edgepack-plan`).
4. `apply.sh` — dry-run by default; `--apply` installs via the hardened `edgepack-installer` path.

Example prompts: "Install Edge Pack on this machine.", "Install Edge Pack with
GStreamer.", "Which Edge Pack profile fits this box?", "Is this system
supported by Edge Pack?"

See [skills/edgepack-install/SKILL.md](skills/edgepack-install/SKILL.md) and the
[decision table](skills/edgepack-profiles/references/selection-rules.md) for details.

## Requirements

- The `edgepack-installer` source tree (this repo) or an installed
  `edgepack-installer` binary. Scripts locate it automatically; otherwise set
  `EDGEPACK_REPO=/path/to/edge-pack`.
- Python 3; installing requires root (the scripts elevate with `sudo`).

## License

MIT, matching the rest of the repository.
