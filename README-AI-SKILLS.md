# Edge Pack AI Skills (Claude Code)

Install [Intel Edge Pack](README.md) by asking **Claude Code** in plain English
— "Install Edge Pack on this machine." The skill does what the Edge Pack TUI
wizard does (detect the hardware, pick the right profile, install the
metapackages), but automatically: you never edit YAML, pick metapackages by
hand, or run `apt` yourself.

---

## 1. Quick start

**Step 1 — Clone the repo and enter it**

```bash
git clone https://github.com/open-edge-platform/edge-pack.git
cd edge-pack
```

The skill ships inside the repo at `.claude/skills/edgepack-install/`, so there
is **nothing to install** — Claude Code finds it automatically when you launch
it from the repo.

**Step 2 — Launch Claude Code in the repo**

```bash
claude
```

**Step 3 — Type a prompt**

Just say what you want. For example:

```
Install Edge Pack on this machine.
```

Other prompts that trigger the skill:

```
Set this box up with Intel edge software, with GStreamer and manageability.
Which Edge Pack profile would you install here, and why?
Is this system supported by Edge Pack?
Show me what Edge Pack would install before doing anything.
```

Claude detects the host, auto-selects the best profile, shows you the plan, and
installs — pausing to ask **only** if a choice is genuinely tied. A reboot is
recommended after a successful install.

---

## 2. What the skill can do

One skill, `edgepack-install`, covers the whole flow. Everything is read-only
until you explicitly ask to install.

| Capability | Say something like | Changes the system? |
|---|---|---|
| **Check support** | "Is this system supported by Edge Pack?" | No — read-only |
| **Recommend a profile** | "Which Edge Pack profile fits this box, and why?" | No — read-only |
| **Preview packages** | "Show me what Edge Pack would install first." | No — read-only |
| **Install (auto)** | "Install Edge Pack on this machine." | Yes — installs |
| **Install with extras** | "Install Edge Pack with GStreamer and manageability." | Yes — installs |

Under the hood the skill runs four small scripts, which Claude calls for you:

| Script | Role | Changes the system? |
|---|---|---|
| `detect.py` | Host facts: platform, Ubuntu version, kernel variant, TSN NIC, IPU. | No |
| `resolve.py` | Auto-selects base profile + add-ons; flags tied options. | No |
| `plan.py` | Previews the exact packages and versions. | No |
| `apply.sh` | Installs via the hardened `edgepack-installer` path. | Only with `--apply` |

---

## Details

### How the automatic selection works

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

**Claude asks you only in these tied cases:**

1. Multiple base profiles are supported and there's no kernel signal
   (standard vs. realtime on Ubuntu 26.04).
2. An IPU camera is present — the `ipu` add-on preseeds a specific GMSL board +
   sensor, so it's always proposed for confirmation, never auto-added.

Everything else is automated.

### Safety

- **Read-only by default.** Detection, resolution, and the preview never change
  the system.
- **Install is explicit and elevated.** Installing is a separate step, requires
  root (the skill elevates with `sudo`), and always goes through the tested
  `edgepack-installer` path (HTTPS repo + key enforcement, debconf preseed, apt
  streaming) — it never calls `apt` directly.
- **Logs.** Each install writes
  `/var/log/edgepack/edgepack-installer-<timestamp>.log` (apt transcript) and
  `edgepack-packages-<timestamp>.log` (the installed software list).
- **Reboot** is recommended after a successful install so kernel/driver changes
  take effect.

### Requirements

- The `edgepack-installer` source tree (this repository) **or** an installed
  `edgepack-installer` binary. The skill locates it automatically; if it can't,
  set `EDGEPACK_REPO=/path/to/edge-pack`.
- Python 3. Installing requires root (the skill elevates with `sudo`).
- A supported Intel platform on a supported Ubuntu release — the skill will tell
  you if yours isn't, and stop rather than force an install.

### Troubleshooting

| Symptom | Fix |
|---|---|
| Claude doesn't find the skill | Launch `claude` from inside the repo (the skill lives in `.claude/skills/`), then start a new chat. For global use on every project, run `edgepack-skills/install.sh --targets claude`. |
| "could not locate edgepack-installer" | Run from inside the repo, or set `EDGEPACK_REPO=/path/to/edge-pack`. |
| Reports the host as unsupported | Expected on non-Intel or unsupported OS/kernel; the detection output explains the blocking reason. |
| It keeps asking a question | That choice is a genuine tie (base standard-vs-realtime, or an IPU present). Answer once and it proceeds. |
| Want to see packages first | Ask "show me what it would install" for a read-only preview before anything changes. |

### Also works in Cursor and GitHub Copilot

The same skill is committed for other assistants, so cloning the repo is enough
for them too:

- **Cursor** — `.cursor/skills/edgepack-install/`; open the repo and start a new chat.
- **GitHub Copilot** — `.github/prompts/*.prompt.md` + `AGENTS.md`; use `/edgepack-install` or `/edgepack-detect` in Copilot Chat.

### Under the hood

The skill is a thin, auditable wrapper around the installer's own logic — it
does not reimplement apt, repo, or key handling. For maintainers:

- Skill definition: [`.claude/skills/edgepack-install/SKILL.md`](.claude/skills/edgepack-install/SKILL.md)
- Decision rules: [`.claude/skills/edgepack-install/references/selection-rules.md`](.claude/skills/edgepack-install/references/selection-rules.md)
- Metapackage vocabulary: [`.claude/skills/edgepack-install/references/metapackages.md`](.claude/skills/edgepack-install/references/metapackages.md)
- Developer guide: [`edgepack-skills/README.md`](edgepack-skills/README.md)

Modeled on
[NVIDIA-AI-IOT/jetson-device-skills](https://github.com/NVIDIA-AI-IOT/jetson-device-skills).

## License

MIT, matching the rest of the repository.
