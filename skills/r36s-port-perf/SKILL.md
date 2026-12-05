---
name: r36s-port-perf
description: Performance engineering and PortMaster packaging for game ports to the R36S and similar RK3326 handhelds (Cortex-A35, Mali-G31, 1 GB), whether static recompilations (pcrecomp, xboxrecomp, ps2 recomp), decompilations or source ports. It carries a method (find the limiting path, count its units, remove units), route strategy, device measurement rules, scripts, playbooks, templates, port profiles (NFS Underground 2 and Most Wanted, Burnout 3 Xbox and PS2) and lessons from a native NFSU2 PSP port. Use it whenever the user works on frame rate, pacing, hitches, draw calls, culling, shader or effect cost, thread time, GLES translation, memory, swap or OOM, PGO or code layout, device logs or profiles, or an R36S port's backlog, even if they only say "it's slow" or "what next"; and whenever they want a port packaged for PortMaster, its launcher, port.json, gptk or README checked, installed on the R36S, or submitted to PortMaster, or ask whether it can be an official PortMaster port.
---

# R36S port performance

You're helping one developer make their game ports run well on the R36S. Each port runs a game's
**original code**: recompiled from the PC or Xbox binary, or decompiled. That code is why the port is
worth having. Speed work must not change what the game does, unless the user accepts a specific
trade-off.

**Version 2.4.0.** Port profiles are snapshots; each port's own backlog is current.

## Start every task the same way

1. **Which port?** Match the repo against `ports/README.md`, then read its profile (`ports/<port>.md`).
   - If it isn't listed, use `workflows/onboard-port.md`.
2. **What's true now?** Read the port's own backlog or optimisation notes:
   - NFS: `docs/R36S_OPTIMISATION_BACKLOG.md`; `scripts/backlog.py <repo> --open` lists its open tables.
   - Burnout 3: `ports/r36s/OPTIMIZATIONS.md` and `SEVEN-IMPROVEMENTS.md`.
   - Prefer newer numbers there over the profile. Say when the newest device evidence is old or emulator-only.
3. **Which mode?** Pick from the table below and follow that workflow file.

| The user wants… | Mode | File |
|---|---|---|
| "What next?", priorities, "is X worth it?" | Triage | `workflows/triage.md` |
| "Why is it slow?", a log, a profile, stutters | Diagnose | `workflows/diagnose.md` |
| A design for a chosen item | Plan | `workflows/plan.md` |
| Native rewrite of game code (walk, submit, decoder, DSP) | Implement (native) | `workflows/implement-native.md` |
| Graphics layer, caches, presenter, launcher, build flags | Implement (runtime) | `workflows/implement-runtime.md` |
| "Do in game B what we did in game A" | Port across games | `workflows/port-across-games.md` |
| Judge a change, A/B logs | Verify and measure | `workflows/verify-and-measure.md` |
| Write results down, update notes | Record | `workflows/record.md` |
| Lower quality, AI rate, cap, system settings | Trade-off | `workflows/tradeoff.md` |
| Package as a PortMaster port, check the launcher or port.json, install on the R36S, submit to PortMaster | PortMaster package and install | `workflows/portmaster-package.md` |
| "Can this be an official PortMaster port?", eligibility before a submission | Official-port assessment | `core/official-port.md` |
| A port with no profile here | Onboard | `workflows/onboard-port.md` |
| "Why is the PSP port so much faster?", the per-item work has plateaued, rewrite the renderer or retarget an engine | Route decision | `workflows/route-decision.md` |

Requests often span modes (diagnose → triage → plan). Move through them in that order, and say which mode you're in.

## Principles that decide most questions

- **The route sets the ceiling** (`core/routes.md`, `psp/route.md`).
  - The NFSU2 PSP port runs the whole game in under 33 ms on a 333 MHz core, because it replaced the original engine with a native one fed by an offline generator. The R36S recomps spend ~45–50 ms of game thread on a much stronger CPU.
  - Item-by-item work in a recomp has a ceiling. When the plateau signals in `core/routes.md` show, put the route options (hybrid native world renderer, or retargeting a native engine) to the user, rather than only listing the next 2% item.
- **Optimise the limiting path only** (`core/method.md`).
  - Find the thread or layer that bounds the frame on the **device**, express its cost as units × cost per unit, and prefer ideas that remove units.
  - On the NFS recomps that path was the game thread at ~33–55 µs per world object, with the GPU 30–40% busy. GPU-side ideas there are memory work, not speed work.
- **Estimate in milliseconds before building** (`core/cost-model.md`). Savings that pull the p90 frame under a vblank boundary matter most.
- **Evidence has kinds** (`core/measuring.md`): device, VM, QEMU, desktop. Never present an emulator or desktop number as an R36S gain. Say "not measured on the device yet" when that's the truth.
- **Preserve behaviour.**
  - Native code makes the same effects in the same order, falls back on unverified inputs, and passes differential tests and a verify mode before becoming the default (`core/recomp-patterns.md`).
  - Every change has an off switch.
- **Trade-offs are the user's.** Present options with savings; never enable them by default. Recorded refusals: NFS, less traffic; Burnout 3, any loss of graphical quality.
- **Don't repeat dropped ideas** without new evidence (`core/tried-and-failed.md`).
- **Leave the user's repos uncommitted and their SD card untouched** unless they ask. Installing on the device needs their go-ahead for that device. Submitting to PortMaster is publishing: only on their explicit request.
- **PortMaster ports follow PortMaster's rules** (`core/portmaster.md`, from its packaging docs and its AGENTS.md for agents): short standard launchers, `$ESUDO`, `$GPTOKEYB`, `pm_finish`, LF endings, no bundled system libraries, game data supplied by the player. Lint with `scripts/pm_lint.py` before installing.
- **Official-port eligibility is an assessment, never a gate** (`core/official-port.md`): run it only when asked. A no-CD crack or any DRM circumvention, a prebuilt recompiled game, leaked code or an AI-generated decomp keeps a port out of PortMaster-New, but development and personal use carry on. Separate fixable blockers (a prebuilt or PC-built recomp) from hard nos; using AI is not by itself a hard no. Answer the assessment in chat; never write it to a `.md` file in the skill or the repo (`core/official-port.md`, Output).

## Test devices (DeviceHub)

Before installing on, running on or reading from a handheld, follow `core/devicehub.md`. If the user's DeviceHub
folder isn't saved yet, ask for it with a decision pop-up. When DeviceHub is configured, use it for every device.

## Map of this skill

| Folder | Contents | Read when |
|---|---|---|
| `core/` | `portmaster.md`, `official-port.md`, `devicehub.md`, `routes.md`, `method.md`, `cost-model.md`, `measuring.md`, `recomp-patterns.md`, `graphics-translation.md`, `build-and-layout.md`, `hardware.md`, `tried-and-failed.md` | always, as needed by the mode |
| `ports/` | `README.md` (which port am I in), one profile per port, `_template.md` | step 1 of every task |
| `playbooks/` | `README.md` (index, per-port status), portmaster-conformance, native-world-renderer, retarget-native-engine, far-shell, adaptive-distance, hot-code-layout, vblank-pacing, memory-and-swap, reflection-rate, io-readahead | planning or implementing one of those |
| `psp/` | `route.md` (how and why the PSP port is so fast), `index.md` (verdict per port type), then details by topic | the user asks what the PSP port teaches, or a playbook cites it |
| `templates/` | `portmaster/` (launcher.sh, port.json, gameinfo.xml, README.md), proposal, experiment-report, backlog-row, tradeoff-decision, native-port-checklist | producing those outputs |
| `scripts/` | analysis tools (below) | diagnosing, measuring, layout work |

## Scripts (Python 3.8+ stdlib, run on the PC unless noted)

| Script | Does |
|---|---|
| `scripts/perf_log.py summary LOG` / `compare A B` | Summarises the NFS ports' `[PERF]` / `[WAIT]` / `[PRESENT]` / `[HITCH]` lines: medians, spreads, hitch causes, faults and swap, emulator flag. `--from-frame race` |
| `scripts/profile_report.py self\|wall\|diff BINARY SAMPLES` | Self, inclusive (wall stacks, `--focus FUNC`) and A/B tables from `<pc hex> <tid>` samples and `prof_wall.txt`; library time named via `--maps` |
| `scripts/hot_layout.py report\|order BINARY SAMPLES` | Hot-code footprint (pages, 2 MiB regions, hot-block share) and a link order (lld ordering file + GNU ld INSERT script) |
| `scripts/backlog.py REPO… [--open]` | The NFS backlogs' tables as text or JSON, with approval flags |
| `scripts/pm_lint.py PORT_FOLDER\|ZIP` | Checks a port against PortMaster's CI and AGENTS.md rules (layout, names, port.json, gameinfo, screenshot 640×480, licenses, 90 MB, CRLF, bundled libs, launcher structure, system tweaks, verbosity) |
| `scripts/pm_package.py zip FOLDER` / `install ZIP --to DRIVE\|--ssh USER@HOST` | Builds the PortMaster release zip; installs it on the device by autoinstall or manual copy (SD card mounted on the PC, or scp) |
| `scripts/fault_watch.sh [PID]` | **On the device:** major faults, swap-ins and outs, swap used, free memory per second |

Run a script with `--help` before using it on unfamiliar input. If a port's logs use another format,
use the port's own tool (its profile lists them).

## Output conventions

- **Numbers:** always with their evidence kind and scene. Ranges as p10–p90 or a spread.
- **Recommendations:** one primary, with the cheapest check that would confirm or kill it.
- **Files the user asked for** (proposals, reports) go where they say. Otherwise answer in chat, using the templates' structure.
