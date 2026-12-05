# Package a port for PortMaster and install it on the device

**Use when:**
- the user wants a port packaged as a PortMaster port;
- or installed on their R36S (or another handheld);
- or checked against PortMaster's rules;
- or prepared for submission to PortMaster-New.

Rules: core/portmaster.md. Templates: templates/portmaster/.

## Steps

1. **Know the port's packaging today.** Read its profile's "Packaging" section and the repo's package folder (e.g. `ports/r36s/package/`), its `port.json`, launcher and `.gptk`. Note the build output: binary name and size, libs, and what the launcher does.

2. **Lay out the submission folder**, as a staging directory outside the port repo unless the user wants it committed: `<portdir>/` with
   - `port.json` (from templates/portmaster/port.json, `rtr: false` for commercial games);
   - `README.md`;
   - `screenshot.png` (640×480, from a device or emulator capture of gameplay);
   - `gameinfo.xml`;
   - `"Port Name.sh"`;
   - `<portdir>/` holding the binary (`<name>.aarch64`), the `.gptk`, the cfg, `licenses/LICENSE.<component>.txt` and any `libs.aarch64/`.
   - **The port directory is the existing one** (`nfsu2`, `nfsmw`, `takedawn`…), so players' `gamedata/` and saves keep their place.

3. **Write the launcher from templates/portmaster/launcher.sh.**
   - Add only the lines this port really needs. For the recomps: the renderer and audio environment variables they rely on, and the cfg read.
   - Port-specific system tweaks (governors, swap, THP, drop_caches) stay out of the PortMaster launcher, or opt-in only (playbooks/portmaster-conformance.md). **Ask the user**: their performance work relies on some of them.
   - Games that read the pad through SDL (the recomps) start `$GPTOKEYB "<binary>.aarch64" &` without `-c`.

4. **Lint:** `python scripts/pm_lint.py <staging>/<portdir>`.
   - Fix every ERROR.
   - Each WARNING is either fixed or explained to the user, e.g. a governor setting they want to keep as opt-in.
   - **Files ≥ 90 MB** (MW's binary is 110 MB):
     - fine for a local zip;
     - for a PortMaster-New PR, split them with `tools/build_data.py` in that repo.

5. **Build the zip:** `python scripts/pm_package.py zip <staging>/<portdir> --out <dir>`, then `python scripts/pm_lint.py <dir>/<portdir>.zip`.

6. **Install** (needs the user's go-ahead for this device):
   - **DeviceHub first** (core/devicehub.md): if the user has it, `devhub install` replaces the methods below.
   - **Card mounted on the PC:** `python scripts/pm_package.py install <zip> --to <ROMs drive>`.
     - `--mode autoinstall` (default) when PortMaster is on the device;
     - `--mode manual` on a fresh dArkOS without PortMaster.
   - **Over the network:** `python scripts/pm_package.py install <zip> --ssh <user>@<host> [--cfw rocknix|knulli|muos]`, with the user's own SSH access. Use `--dry-run` first.
   - The player's game files go to `ports/<portdir>/gamedata/` separately. Never copy them anywhere else, and never into a zip.
   - Updating an installed port overwrites port files only: `gamedata/` and `conf/` stay.

7. **Verify on the device:**
   - the port appears under Ports, starts, and quits with the exit hotkey;
   - read `ports/<portdir>/log.txt`;
   - for performance, use the port's usual logs (core/measuring.md).

8. **Submitting to PortMaster** is a separate decision. When the user asks whether the port can be official, or before a submission, run core/official-port.md; its verdict never stops steps 1–7. Follow core/portmaster.md §10 only when the user asks, after settling §11 (recompiled commercial binaries) with the PortMaster crew. Remember the multi-device testing matrix (§8): testing on only one device gets a port rejected.

## Output
- The staging folder;
- the lint report;
- the zip path and size;
- what was installed where (or the exact command to run);
- what the user still has to do: copy game data, ask PortMaster about the binaries, test on other CFWs.
