# Changelog

## 2.4.0 — 2026-12-05
- **DeviceHub**: `core/devicehub.md` and a SKILL.md section. The agent uses the user's DeviceHub for devices and asks for its folder with a decision pop-up if none is saved. `install.ps1` shows a folder pop-up and `install.sh` prompts; the path is saved per user, never hard-coded.

## 2.3.0 — 2026-12-05
- **Official-port assessment**: `core/official-port.md` checks whether a port could be accepted into PortMaster-New or multiverse, from the crew's content rules R1–R22 (as collected in the *Complete PortMaster Porting Reference*, rev. 2026-12-04): no shipped or PC-translated game code, on-device recomp only, vetted decomps to multiverse, no leaks, no AI-generated decomps or recomps, legal copies only, no DRM workarounds, tool rules for apps, plus packaging and testing. Verdicts: eligible, eligible after changes, unknown, not eligible. It is run only when asked and never blocks development.
- `core/portmaster.md` §7, §10 and §11, `workflows/portmaster-package.md` step 8, the SKILL.md mode table and principles, and the port template point to it.

## 2.2.0 — 2026-11-14
- **PortMaster packaging and device install**: `core/portmaster.md` (layout, names, port.json v4 schema and genres, gameinfo.xml, screenshot, licenses, launcher structure and AGENTS.md rules, gptokeyb, libraries, rejection causes, testing matrix, install paths per CFW, submission to PortMaster-New, open question on recompiled commercial binaries), `workflows/portmaster-package.md`, `playbooks/portmaster-conformance.md` (with an audit of every port), `templates/portmaster/` (launcher.sh, port.json, gameinfo.xml, README.md).
- Scripts: `pm_lint.py` (PortMaster CI and AGENTS.md checks) and `pm_package.py` (release zip; install by autoinstall or manual copy to a mounted SD card or over scp).
- Port profiles get a Packaging section; Burnout 3 PS2 profile index path fixed (a mangled `\\b`); the validator now rejects control characters and CRLF scripts.

## 2.1.0 — 2026-11-05
- **Route strategy**: `core/routes.md` (A engine-preserving, B hybrid native world renderer, C native engine with a generator, C′ retarget), `psp/route.md` (how the PSP port's route makes it fast, what it costs), `workflows/route-decision.md`, with plateau signals in triage.
- New playbooks: `native-world-renderer.md` (route B; far-shell is its stage 1) and `retarget-native-engine.md` (route C′).
- Every port profile has a Route section; the template too.

## 2.0.0 — 2026-11-05
- **Generic R36S skill** (`r36s-port-perf`), replacing the NFS-only `nfs-r36s-perf`.
- **Router `SKILL.md`** with ten work modes in `workflows/`: triage, diagnose, plan, implement-native, implement-runtime, port-across-games, verify-and-measure, record, tradeoff, onboard-port.
- **`core/`**: method (limiting path, units), cost model, measuring, recompiled-code patterns, graphics translation on the Mali, build and code layout, hardware, tried-and-failed.
- **`ports/`**: profiles for the NFSU2 and NFSMW pcrecomp ports (plus their shared runtime) and Burnout 3 Takedawn (xboxrecomp), an index that recognises each repo, and a template for new ports.
- **`psp/`**: the NFSU2 PSP port's lessons, with verdicts per port type (engine-preserving vs engine-owning).
- **`playbooks/`**: seven playbooks with fixed sections and per-port status.
- **`templates/`**: proposal, experiment report, backlog row, trade-off decision, native-port checklist.
- **`scripts/`**: `perf_log.py` (NFS runtime logs: summary and A/B), `profile_report.py` (self, wall-inclusive, diff), `hot_layout.py`, `backlog.py`, `fault_watch.sh`, and the shared `r36slib.py`.
- `tools/validate_skill.py`, `adapters/` snippets for AGENTS.md and CLAUDE.md, six eval cases.

## 1.0.0 — 2026-11-05
- First version: `nfs-r36s-perf`, NFS-only.
