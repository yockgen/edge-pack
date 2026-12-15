# Edge Pack AI Skills

Install [Intel Edge Pack](README.md) by asking an AI assistant in plain
language — "Install Edge Pack on this machine." The AI skill does what the
Edge Pack TUI wizard does (detect the hardware, pick the right profile, install
the metapackages), but automatically, and it works inside **Claude Code**,
**Cursor**, and **GitHub Copilot**.

> You never edit YAML, pick metapackages by hand, or run `apt` yourself. You
> describe what you want; the skill detects the box, chooses the best option,
> and only stops to ask when the choice is genuinely a tie.

---

## What it does

Edge Pack groups Intel platform drivers and runtimes (graphics, media, NPU, IPU
camera, TSN, manageability, realtime) into a few apt **metapackages**. The only
real choices are a **base profile** and optional **add-ons**. This skill makes
those choices for you:

1. **Detects** the CPU/platform, Ubuntu version, running kernel, and attached
   hardware (TSN-capable NIC, IPU camera).
2. **Auto-selects** the best base profile and the add-ons the hardware clearly
   needs.
3. **Installs** through the same hardened, tested `edgepack-installer` path the
   TUI uses (HTTPS repo + key enforcement, debconf preseed, apt streaming,
   logs). The skill never calls `apt` directly.
4. **Asks you only when options are tied** — otherwise the whole thing is
   hands-off.

### Features

| Feature | What it means for you |
|---|---|
| **Natural-language install** | "Install Edge Pack", "...with GStreamer", "which profile fits this box?" — no flags to memorize. |
| **Automatic hardware detection** | CPU/platform, Ubuntu version, kernel variant, TSN NIC, and IPU camera are read from the host, never guessed. |
| **Best-profile auto-selection** | Picks `base-realtime` on a realtime (PREEMPT_RT) kernel, `base-standard` otherwise, constrained to what your platform/OS supports. |
| **Hardware-driven add-ons** | A detected TSN NIC adds `tsn` automatically; a detected IPU camera is proposed for confirmation. |
| **Asks only when truly ambiguous** | The one or two tied questions are asked; everything else is automated. |
| **Safe by default** | Detection, resolution, and preview are read-only. Installing is a separate, explicit step. |
| **Dry-run preview** | See the exact packages and install command before anything changes. |
| **Reuses the tested installer** | Repo/key/HTTPS enforcement, preseed, logging, and reboot guidance all come from the real installer — not reimplemented. |
| **Three tools, one behavior** | Identical workflow in Claude Code, Cursor, and GitHub Copilot. |

### What it will NOT do

- It won't install on **unsupported hardware or OS** — it detects that and
  stops with the reason, rather than forcing an install.
- It won't do flashing, custom kernel builds, or non-apt provisioning.
- It won't run the real install while a choice is still unresolved.

---

## Just clone the repo — no install step

The skill is committed into the directories each tool already reads from, so
cloning (or opening) this repository is all you need:

| Tool | Reads the skill from (committed in this repo) |
|---|---|
| Claude Code | `.claude/skills/edgepack-install/` |
| Cursor | `.cursor/skills/edgepack-install/` |
| GitHub Copilot | `.github/prompts/*.prompt.md` + `AGENTS.md` |

Open this repo in Claude Code or Cursor (start a new chat so it's picked up), or
use `/edgepack-install` in GitHub Copilot Chat. That's it.

### Optional: make it available outside this repo

If you want the skill in Claude Code / Cursor for **every** project (not only
when this repo is open), install it at the user level once:

```bash
# ~/.claude/skills + ~/.cursor/skills:
edgepack-skills/install.sh --targets claude,cursor
```

Or drop the Copilot prompts + `AGENTS.md` into another repo:

```bash
edgepack-skills/install.sh --targets copilot --project /path/to/repo
```

`install.sh` is purely a convenience for these out-of-repo cases — it is **not**
required to use the skill inside this repository.

---

## How to use it

### Claude Code / Cursor

Just talk to the assistant. It recognizes the intent and runs the skill:

- `Install Edge Pack on this machine.`
- `Set this box up with Intel edge software, with GStreamer and manageability.`
- `Which Edge Pack profile would you install here, and why?`
- `Is this system supported by Edge Pack?`
- `Show me what Edge Pack would install before doing anything.`

### GitHub Copilot

In Copilot Chat, use the slash prompts:

- `/edgepack-install` — detect, auto-select, and install (asks only on ties).
- `/edgepack-detect` — read-only support/hardware check.

### A typical session

1. You: *"Install Edge Pack on this machine."*
2. The skill detects the host. If it's **unsupported**, it stops and tells you
   why.
3. It auto-selects the base profile and hardware add-ons.
   - If everything is unambiguous → it shows the plan and installs.
   - If a choice is tied (see below) → it asks you that one question, then
     continues automatically.
4. It installs via the hardened installer, then reports the base + add-ons +
   metapackages, the log paths, and that **a reboot is recommended**.

---

## How the automatic selection works

**Base profile** is chosen from the running kernel, limited to what your
platform and OS support:

- Realtime (PREEMPT_RT) kernel → `base-realtime`
- Otherwise → `base-standard`
- Ubuntu 24.04 always resolves to `base-standard`; Ubuntu 26.04 resolves by
  kernel and only asks when there is no kernel signal.

**Add-ons** come from two sources:

- *From hardware* — a detected TSN-capable NIC adds `tsn` (unless the base
  already bundles it); a detected IPU camera **proposes** `ipu`.
- *From your request* — `ffmpeg`, `gstreamer`, and `manageability` are added
  only when you ask for them in words.

**It asks you only in these tied cases:**

1. Multiple base profiles are supported and there's no kernel signal
   (standard vs. realtime on Ubuntu 26.04).
2. An IPU camera is present — the `ipu` add-on preseeds a specific GMSL board +
   sensor, so it's always proposed for confirmation, never auto-added.

Everything else is automated.

---

## Safety

- **Read-only by default.** Detection, resolution, and the preview never change
  the system.
- **Install is explicit and elevated.** The actual install is a separate step,
  requires root (the skill elevates with `sudo`), and always goes through the
  tested `edgepack-installer` path.
- **Logs.** Each install writes
  `/var/log/edgepack/edgepack-installer-<timestamp>.log` (apt transcript) and
  `edgepack-packages-<timestamp>.log` (the installed software list).
- **Reboot** is recommended after a successful install so kernel/driver changes
  take effect.

---

## Requirements

- The `edgepack-installer` source tree (this repository) **or** an installed
  `edgepack-installer` binary. The skill locates it automatically; if it can't,
  set `EDGEPACK_REPO=/path/to/edge-pack`.
- Python 3. Installing requires root (the skill elevates with `sudo`).
- A supported Intel platform on a supported Ubuntu release — the skill will tell
  you if yours isn't.

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| Assistant doesn't find the skill | Make sure you opened this repo (the skill lives in `.claude/skills/` and `.cursor/skills/`), then start a new chat. For global use, run `edgepack-skills/install.sh --targets claude,cursor`. |
| "could not locate edgepack-installer" | Run from inside the repo, or set `EDGEPACK_REPO=/path/to/edge-pack`. |
| Reports the host as unsupported | Expected on non-Intel or unsupported OS/kernel; the detection output explains the blocking reason. |
| It keeps asking a question | That choice is a genuine tie (base standard-vs-realtime, or an IPU present). Answer once and it proceeds. |
| Want to see packages first | Ask "show me what it would install" (Claude/Cursor) or run `/edgepack-detect` (Copilot) for a read-only preview. |

---

## Under the hood

The skill is a thin, auditable wrapper around the installer's own logic — it
does not reimplement apt, repo, or key handling. For maintainers and the full
decision table:

- Skill definition: [`edgepack-skills/skills/edgepack-install/SKILL.md`](edgepack-skills/skills/edgepack-install/SKILL.md)
- Decision rules: [`edgepack-skills/skills/edgepack-install/references/selection-rules.md`](edgepack-skills/skills/edgepack-install/references/selection-rules.md)
- Metapackage vocabulary: [`edgepack-skills/skills/edgepack-install/references/metapackages.md`](edgepack-skills/skills/edgepack-install/references/metapackages.md)
- Developer guide: [`edgepack-skills/README.md`](edgepack-skills/README.md)

Modeled on
[NVIDIA-AI-IOT/jetson-device-skills](https://github.com/NVIDIA-AI-IOT/jetson-device-skills).

## License

MIT, matching the rest of the repository.
