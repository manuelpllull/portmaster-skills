# r36s-port-perf: an agent skill for game ports on the R36S (performance and PortMaster packaging)

A portable [Agent Skill](https://agentskills.io): a `SKILL.md` folder that Claude Code, Codex (GPT),
OpenCode and Antigravity all load. It helps an agent do performance work on game ports for the R36S and
other RK3326 handhelds (Cortex-A35, Mali-G31, 1 GB RAM, PortMaster). It covers:
- static recompilations (pcrecomp, xboxrecomp…);
- decompilations;
- source ports.

It's generic at its core, and specific where it has evidence:

- **Port profiles** for the user's ports:
  - NFS Underground 2 and Most Wanted (pcrecomp, D3D9 → GLES);
  - Burnout 3 "Takedawn" (xboxrecomp, NV2A → GLES 3);
  - a template, so a new port gets onboarded the same way.
- **Measured lessons** from a native NFSU2 PSP port, each with a verdict for engine-preserving ports (recomps) and engine-owning ports (decomps, own renderer).

## Layout

```
skills/r36s-port-perf/
  SKILL.md            router: start-of-task steps, eleven work modes, principles, map, scripts
  workflows/          triage, diagnose, plan, implement-native, implement-runtime, port-across-games,
                      verify-and-measure, record, tradeoff, onboard-port, route-decision,
                      portmaster-package
  core/               portmaster, routes, method, cost-model, measuring, recomp-patterns, graphics-translation,
                      build-and-layout, hardware, tried-and-failed
  ports/              README (which port am I in), nfsu2, nfsmw, nfs-pcrecomp-runtime,
                      burnout3-takedawn, _template
  playbooks/          portmaster-conformance, native-world-renderer, retarget-native-engine, far-shell, adaptive-distance, hot-code-layout, vblank-pacing,
                      memory-and-swap, reflection-rate, io-readahead (fixed sections, per-port status)
  psp/                the PSP port's route (why it's fast) and its lessons with verdicts per port type
  templates/          portmaster/ (launcher, port.json, gameinfo.xml, README), proposal, experiment-report, backlog-row, tradeoff-decision, native-port-checklist
  scripts/            pm_lint.py, pm_package.py, perf_log.py, profile_report.py, hot_layout.py, backlog.py, fault_watch.sh, r36slib.py
  evals/              six test cases (not installed)
tools/validate_skill.py   structural checks (run before installing)
adapters/                 AGENTS.md / CLAUDE.md snippets for the port repositories
install.ps1, install.sh   installers for every agent
```

## How the agent works with it

Every task starts the same way:
1. Find the port's profile.
2. Read the port's own backlog, which beats the profile's snapshot.
3. Pick a work mode.

The principles are:
- the **route** (original engine, hybrid, or native engine with a generator) sets the ceiling; the PSP port shows what the native route reaches;
- optimise only the **limiting path** found on the device, estimated in milliseconds;
- label every number with its evidence kind (device, VM, QEMU, desktop);
- preserve the game's behaviour, with switches and verify modes;
- leave trade-offs to you;
- don't repeat dropped ideas.

## Install

Windows (PowerShell):

```powershell
python tools\validate_skill.py
.\install.ps1                                         # Claude Code, Codex, Antigravity (user-wide)
.\install.ps1 -Agents opencode                        # OpenCode's own folder, if you use none of the above
.\install.ps1 -Project E:\projects\takedawn-r36s      # only inside one repo
.\install.ps1 -Uninstall
```

macOS / Linux / Git Bash:

```sh
python3 tools/validate_skill.py && sh install.sh
sh install.sh --project ~/src/nfsmwpc-recompiled-r36s
```

**DeviceHub (optional).** If you share test handhelds with
[DeviceHub](https://github.com/Knifethrower/DeviceHub), the installer asks for its folder (a pop-up on Windows, a
prompt in `install.sh`) and saves it in `~/.config/r36s-port-perf/devicehub-dir`. Pass `-DeviceHub <folder>` or
`--devicehub <folder>` to set or change it. If it was never saved, the agent asks the first time it needs a device.

| Agent | User-wide folder | Project folder |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Codex (GPT) | `~/.agents/skills/` | `.agents/skills/` |
| OpenCode | `~/.config/opencode/skills/`, and it also reads `~/.claude/skills/` and `~/.agents/skills/` | `.opencode/skills/`, `.claude/skills/`, `.agents/skills/` |
| Antigravity | `~/.gemini/config/skills/` (legacy `~/.gemini/antigravity/skills/`) | `.agents/skills/` |

These folders are as documented in November 2026:
[Codex](https://developers.openai.com/codex/skills), [OpenCode](https://opencode.ai/docs/skills),
[Antigravity](https://antigravity.google/docs/skills).

If Antigravity doesn't show the skill under Customizations (global skills on Windows have been
unreliable for some users), install it per project.

To make agents pick the skill up in a port repo without being asked, add `adapters/AGENTS.md.snippet` to
the repo's `AGENTS.md` (Codex, OpenCode, Antigravity) and `adapters/CLAUDE.md.snippet` to its `CLAUDE.md`.

## Test

```sh
python tools/validate_skill.py        # structure, links, playbook sections, scripts, eval format
claude plugin eval skills/r36s-port-perf --allow-tools Write,Edit,Bash --scaffold   # optional: real model runs, with and without the skill
```

## Updating

Edit `skills/r36s-port-perf/`, run the validator, then the installer again. When a port's state changes,
the skill's `workflows/record.md` tells the agent to update that port's profile here.
