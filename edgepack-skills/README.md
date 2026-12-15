# Edge Pack Agent Skills

An agent skill that installs [Intel Edge Pack](../README.md) the way the TUI
wizard does, but automated: it detects the hardware and OS, auto-selects the
best base profile and add-on metapackages, and installs them. It pauses to ask
the user only when options are genuinely tied.

Modeled on [NVIDIA-AI-IOT/jetson-device-skills](https://github.com/NVIDIA-AI-IOT/jetson-device-skills).
It reuses the installer's tested logic (`edgepack-installer/edgepack_shared` and
the `edgepack-installer install` path) rather than reimplementing apt, repo, or
key handling.

## Three tool versions

The single source of truth lives in `skills/edgepack-install/` and `copilot/`.
For clone-and-go, the skill is **also committed** into the dirs each tool reads
from, so opening this repo is enough — no install step:

| Tool | Format | Committed in repo at |
|---|---|---|
| Claude Code | Skill (`SKILL.md` + scripts) | `<repo>/.claude/skills/edgepack-install/` |
| Cursor | Skill (same format) | `<repo>/.cursor/skills/edgepack-install/` |
| GitHub Copilot | Prompt files + `AGENTS.md` | `<repo>/.github/prompts/*.prompt.md` + `<repo>/AGENTS.md` |

Claude Code and Cursor share one skill artifact (both read `SKILL.md`). GitHub
Copilot has no skills directory, so it gets `.github/prompts/edgepack-install.prompt.md`
and `edgepack-detect.prompt.md` plus a repo-root `AGENTS.md`.

`install.sh` is only needed to deploy the skill **outside** this repo — e.g.
user-level `~/.claude/skills` / `~/.cursor/skills`, or into another project.

## Layout

```text
edgepack-skills/
  install.sh
  README.md
  skills/edgepack-install/      # the skill (Claude Code + Cursor)
    SKILL.md
    scripts/{_bootstrap.py,detect.py,resolve.py,plan.py,apply.sh,common.sh}
    references/{metapackages.md,selection-rules.md}
    evals/evals.json
    skill-card.md
  copilot/                      # the GitHub Copilot version
    prompts/{edgepack-install.prompt.md,edgepack-detect.prompt.md}
    AGENTS.md
```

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

Restart Claude Code / Cursor (or start a new chat) to pick up the skill. In
GitHub Copilot Chat, run `/edgepack-install` or `/edgepack-detect`.

## What the agent does

1. `scripts/detect.py` — host facts as JSON (platform, OS, kernel variant, TSN NIC, IPU, blocking `issues`).
2. `scripts/resolve.py` — auto-selects base + add-ons; emits `ready` / `needs_confirmation` / `blocked`.
3. `scripts/plan.py` — optional preview of packages and versions.
4. `scripts/apply.sh` — dry-run by default; `--apply` installs via the hardened `edgepack-installer` path.

Example prompts: "Install Edge Pack on this machine.", "Install Edge Pack with
GStreamer.", "Which Edge Pack profile fits this box?", "Is this system
supported by Edge Pack?"

See [skills/edgepack-install/SKILL.md](skills/edgepack-install/SKILL.md) and the
[decision table](skills/edgepack-install/references/selection-rules.md) for details.

## Requirements

- The `edgepack-installer` source tree (this repo) or an installed
  `edgepack-installer` binary. Scripts locate it automatically; otherwise set
  `EDGEPACK_REPO=/path/to/edge-pack`.
- Python 3; installing requires root (the scripts elevate with `sudo`).

## License

MIT, matching the rest of the repository.
