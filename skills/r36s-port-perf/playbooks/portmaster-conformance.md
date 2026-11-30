# PortMaster conformance of a port's launcher and package

## Status
Audit of 2026-11-14 (`scripts/pm_lint.py` and a manual reading):
- **NFSU2** (`ports/r36s/package/NFSU2.sh`, 255 lines):
  - PortMaster is made optional; no `$GPTOKEYB`, no `pm_finish`;
  - raw `sudo` ×7, a `trap`, `export DEVICE_ARCH`, `libs/` instead of `libs.aarch64`;
  - sets governors, creates a 512 MB swapfile, drops caches, changes THP;
  - carries an in-launcher binary update from `.partNN` files (a workaround for a 30 MB card-write limit on the build host);
  - **`nfsu2.gptk` has CRLF line endings**;
  - no screenshot, gameinfo.xml or licenses;
  - `port.json` has non-standard keys (`portver`, `runtimes`) and no porter.
- **NFSMW** (`NFSMW.sh`, 287 lines): has `pm_finish` and `pm_platform_helper`; otherwise the same tweaks and a `trap`. The binary is **110 MB** (≥ 90 MB: chunking needed for a PortMaster-New PR).
- **Burnout 3 Takedawn** (`Takedawn.sh`, 264 lines): `$ESUDO` used; sets governors; a `trap`; no `$GPTOKEYB`, no `pm_finish`; README.txt, not README.md; no screenshot, gameinfo.xml or licenses.
- **Burnout 3 PS2:** device-test launchers only (`games/burnout3/port/r36s/*.sh`); no PortMaster package yet.

## Goal
Each port installs and runs as a regular PortMaster port on ArkOS/dArkOS, AmberELEC and ROCKNIX, with a
launcher a PortMaster reviewer would accept: standard structure, short, CFW-agnostic. Its performance
needs are kept, but made explicit and opt-in.

## Evidence
- PortMaster-New AGENTS.md:
  - verbose launchers are the top rejection reason;
  - `$ESUDO`, `pm_finish`, no `trap` or `pkill`;
  - CRLF gives a black screen;
  - don't bundle SDL2, libc or GL;
  - testing on one device gets a port rejected.
- CI (build_release.py --do-check): required files, names, 90 MB limit.
- See core/portmaster.md.

## Preconditions
- The user wants PortMaster packaging. For a submission, the open question in core/portmaster.md §11 is answered by the PortMaster crew.
- **The user decides which performance tweaks stay** (governors, swap, THP, drop_caches).
  - The ports' measurements rely on the `performance` governor (NFS, Burnout PS2: approved 2026-11-11).
  - The swapfile is an OOM guard.

## Steps
1. Start from templates/portmaster/launcher.sh and move the port's **necessary** lines over:
   - renderer and audio env vars, the binary name, the game-data check, cfg handling.
   - Drop what control.txt already provides (`DEVICE_ARCH`, controlfolder variants), migration code and validators.
2. **Tweaks the user keeps:** behind a cfg switch (off by default for a PortMaster release), using `$ESUDO`, restored by the launcher's normal end path before `pm_finish`, not by a `trap`. Explain each in README `## Notes`.
3. **Controls:** `$GPTOKEYB "<binary>.aarch64" &` (kill switch). Keep the `.gptk` only if the game needs key emulation, and save it with LF.
4. **Libraries:** rename `libs/` → `libs.aarch64/`. Remove anything on the never-bundle list. Check with `ldd` on each target CFW what is really missing.
5. **Metadata:** port.json (templates/portmaster/port.json, `rtr: false`, porter, genres `racing`), gameinfo.xml, screenshot 640×480, README.md with thanks and Controls, `licenses/` (the port's MIT, the recompiler's licence, ffmpeg or others if bundled, gptokeyb if shipped).
6. **Dev-only machinery** (the `.partNN` binary update, profiling launchers such as "Race Profile") stays in the repo's dev package, not in the PortMaster package.
7. Run `scripts/pm_lint.py` until there are 0 errors and only explained warnings. Build with `pm_package.py zip` and install it (workflows/portmaster-package.md).

## Toggle and logs
- cfg switches for the kept tweaks (e.g. `governor=performance|default`, `swapfile=on|off`), each logged at start into `log.txt` with its old and new value.

## Acceptance
- `pm_lint.py`: 0 errors.
- The port installs by autoinstall and by manual copy on the R36S (ArkOS/dArkOS), starts, quits with the hotkey, and keeps saves across reinstall.
- Performance with the PortMaster launcher matches the dev launcher when the same tweaks are switched on (`perf_log.py compare`).

## Risks and rollback
- **Dropping the governor or swap defaults can lower fps or bring back OOM kills.** Measure before changing defaults.
- **Two launchers to maintain** (dev and PortMaster): keep the PortMaster one as the base, and the dev one as a thin wrapper.
- **Rollback:** the dev package is unchanged.

## Record
- Each port profile's "Packaging" section.
- The status table in playbooks/README.md.
- The port's own README or backlog.
