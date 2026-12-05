# PortMaster: packaging, installing and submitting ports

Snapshot 2026-11-14 of the PortMaster docs and repository:
- portmaster.games/contribute/porting/packaging/, script-templates/, build-environments/;
- tools/json-generator/;
- installation/installing-ports/, supported-handhelds/, runtimes/;
- github.com/PortsMaster/PortMaster-New: README, **AGENTS.md**, tools/build_release.py, tools/libs/util.py, tools/build_data.py;
- github.com/PortsMaster/gptokeyb.

Re-read AGENTS.md before a submission: it is written for AI agents, and the maintainers reject sloppy AI-made ports without discussion.

## Contents
1. Layout and names
2. port.json
3. gameinfo.xml, screenshot, cover, README, licenses
4. The launcher script
5. Controls (gptokeyb)
6. Libraries, runtimes, glibc
7. What gets a port rejected
8. Testing matrix
9. Installing on a device
10. Submitting to PortMaster-New
11. Open questions for recompiled commercial games

## 1. Layout and names

The submission layout (in PortMaster-New, `ports/<portdir>/`):

```
<portdir>/                 the port folder, named like the port directory
  port.json
  README.md
  screenshot.jpg|png       640x480, gameplay
  cover.jpg|png            optional
  gameinfo.xml
  Port Name.sh             the launcher: capitals and spaces allowed, ends in .sh
  <portdir>/               the port directory: SAME name as the outer folder
    licenses/              flat, one LICENSE.<component>.txt per bundled component
    <binary>.aarch64, <portdir>.gptk, libs.aarch64/, gamedata/ ...
```

- **Port directory name:** must survive PortMaster's `name_cleaner` unchanged:
  - lowercase, with only `a-z 0-9 _ - .` allowed;
  - runs of spaces or dots collapse to one `.`;
  - the docs ask it to start with a letter or a digit.
- **Unique names:** the script name and the directory name must be unique across all of PortMaster; CI hard-fails on clashes.
- **Arch suffixes:** binaries are named `<name>.${DEVICE_ARCH}` (`aarch64`, `armhf`, `x86_64`). Extra libraries go in `libs.${DEVICE_ARCH}/`.
- **Game data:** by convention in `<portdir>/gamedata/`. The player copies it there; ports never ship it.

## 2. port.json

Current schema (tools/libs/util.py): root `version` (4; 2 and 3 are upgraded on load), `name`, `items`, `items_opt`, `attr`.

| `attr` key | Default | Notes |
|---|---|---|
| `title`, `desc`, `inst` | `""` | `inst` = what the player must do. With `rtr` true and an empty `inst`, PortMaster fills in "Ready to run." |
| `desc_md`, `inst_md` | `null` | markdown variants |
| `genres` | `[]` | only: action, adventure, arcade, casino/card, fps, platformer, puzzle, racing, rhythm, rpg, simulation, sports, strategy, visual novel, other. Anything else is dropped with a warning |
| `porter` | `[]` | porter names (a list) |
| `image` | `null` / `{}` | filled by the release build |
| `rtr` | `false` | ready to run. **Commercial ports needing the player's files: `false`** |
| `exp` | `false` | experimental (hidden unless the user enables it) |
| `runtime` | `[]` | entries must exactly match keys of `runtimes/runtimes.json` (e.g. `mono-6.12.0.122-aarch64.squashfs`); empty for native ports |
| `min_glibc` | `""` | set only when shipping your own binaries; it hides the port on older-glibc CFWs (2.35 = Ubuntu 22.04). Leave empty for builds that run on ArkOS |
| `reqs` | `[]` | device requirement tags |
| `arch` | `[]` | `["aarch64"]` for these ports; ignored when a runtime is set |

- **`name`** must be `<portdir>.zip` (CI error otherwise).
- **`items`** lists the launcher and `<portdir>/`. No absolute paths and no `..`.
- **Unknown keys are dropped.** The NFS packages' `portver` and `runtimes` keys are ignored.
- **Don't guess the syntax** (AGENTS.md). Copy from a recent similar port and use the JSON Generator (portmaster.games/tools/json-generator/).

Real "files needed" examples are celeste and stardewvalley in PortMaster-New: `rtr: false`, with `inst` telling the player where to copy their files.

## 3. gameinfo.xml, screenshot, cover, README, licenses

- **gameinfo.xml:** `<gameList><game>` with `path` (`./Port Name.sh`), `name`, `desc`, `releasedate` (`YYYYMMDDT000000`), `developer`, `publisher`, `genre` and `image`.
  - CI fails if it's out of sync with the files on disk.
  - Use the Gameinfo Generator.
- **screenshot.{jpg,png}:** exactly 640×480, showing gameplay. **cover.{jpg,png}:** optional.
- **README.md:** shown on the wiki. It must thank the developer or creator. It has sections like `## Notes`, `## Controls` (Button | Action) and `## Compile`. Use the README Generator.
- **licenses/:** a flat folder with one `LICENSE.<component>.txt` per bundled component. That covers the port's own code, the recompiler runtime, SDL (if bundled, but see §6), gptokeyb if shipped, fonts, shaders and any `.so` file.

## 4. The launcher script

**Structure** (from the packaging page and templates; copy a recent native port's script):

1. `#!/bin/bash`, then `XDG_DATA_HOME=${XDG_DATA_HOME:-$HOME/.local/share}`.
2. **controlfolder detection**, in this order: `/opt/system/Tools/PortMaster/`, then `/opt/tools/PortMaster/`, then `$XDG_DATA_HOME/PortMaster/`, else `/roms/ports/PortMaster`.
3. `source $controlfolder/control.txt`, the `mod_${CFW_NAME}.txt` line, then `get_controls`.
   - These provide `$ESUDO`, `$directory`, `$DEVICE_ARCH`, `$DEVICE_RAM`, `$CFW_NAME`, `$GPTOKEYB`, `$sdl_controllerconfig` and others.
4. `GAMEDIR=/$directory/ports/<portdir>`, `cd $GAMEDIR`, and log to `$GAMEDIR/log.txt` (overwritten each run):
   `> "$GAMEDIR/log.txt" && exec > >(tee "$GAMEDIR/log.txt") 2>&1`.
5. **Saves and config:** `bind_directories` / `bind_files`, never raw symlinks (raw symlinks lose saves on Batocera and exFAT).
6. **Environment:**
   - `export LD_LIBRARY_PATH="$GAMEDIR/libs.${DEVICE_ARCH}:$LD_LIBRARY_PATH"`;
   - `export SDL_GAMECONTROLLERCONFIG="$sdl_controllerconfig"`.
7. **Exec bit:** zip extraction drops it, so set it at runtime on the binary.
8. **Controls:** `$GPTOKEYB "<binary>.${DEVICE_ARCH}" [-c "./<portdir>.gptk"] &`, then `pm_platform_helper "$GAMEDIR/<binary>.${DEVICE_ARCH}"`.
9. **Run:** `./<binary>.${DEVICE_ARCH}`.
10. **End:** `pm_finish`.

**Rules (AGENTS.md):**
- **LF line endings only.** CRLF in a `.sh` or `.gptk` gives a black screen and no log.
- **`$ESUDO`, not `sudo`.**
- **No `trap` and no `pkill -9 gptokeyb`.** `pm_finish` and EmulationStation handle process groups.
- **CFW-agnostic:** no hard-coded `/roms`. Don't export variables the defaults already handle (e.g. `DEVICE_ARCH`).
- **Short.** Match the length of comparable ports. Remove migration code, validators and defensive re-implementations. Be able to explain every non-standard line.
- **The `.sh` is committed as 644** (not chmod +x).

## 5. Controls (gptokeyb)

- **What it is:** gamepad → keyboard/mouse emulation, plus the port's **kill switch**. The exit hotkey is configured per device by PortMaster.
- **Games that read the pad through SDL themselves** (the recomps do) should run gptokeyb **without `-c`**: it then only provides the exit hotkey, and the game doesn't receive duplicate key events.
- **`.gptk` syntax:**
  - one `button = key` per line, `#` for comments, lowercase key names;
  - buttons: `a b x y l1 l2 l3 r1 r2 r3 start back guide up down left right left_analog_* right_analog_*`;
  - mouse targets: `mouse_left`, `mouse_right`, `mouse_movement_*`;
  - deadzones: `deadzone_mode` (axial, radial…) and `deadzone`;
  - hotkey combos: `a_hk`… with `add_alt` / `add_ctrl` / `add_shift`;
  - key repeat: `<button> = repeat`.

## 6. Libraries, runtimes, glibc

- **Never bundle** SDL2, libc, libstdc++, libpthread, librt, libGL, libEGL, libGLX, Mesa or GPU drivers. Bundle only what `ldd` shows missing on the target CFWs, in `libs.aarch64/`.
- **The two NFS packages** ship `libs/` with whatever is in it; review it against this rule.
- **Build environment:** Ubuntu 22.04 (glibc 2.35) by default. Older CFWs such as ArkOS need a 20.04 (glibc 2.31) or older baseline: the ports' compat layers (glibc 2.17+ / 2.27 / 2.28) are fine.
- **Runtimes** (Godot, Mono, Java, Python…) are shared squashfs images. Native recompiled ports don't use them.

## 7. What gets a port rejected (AGENTS.md and CI)

- **Verbose AI-generated launchers and READMEs.** This is the top rejection reason.
- **Touching anything outside your port.**
- **CI hard failures:**
  - a duplicate `.sh` or port directory name;
  - a raw file over **90 MB** (split it with `tools/build_data.py` into `<file>.part.NNN` 50 MB chunks; the build rejoins them);
  - a `gameinfo.xml` out of sync with the files.
- **Packaging mistakes:** licenses in subfolders; a screenshot that isn't 640×480; nested duplicate folders; `.gitkeep` files.
- **Hard no:** DRM-bypass or Steam-emulator tooling, and dropping an earlier porter's credit.
- **Hard no** (core/official-port.md): leaked code, AI-generated decomps, DRM circumvention.
- **Rejected until fixed:** prebuilt or PC-built recompiled games, extracted game assets.
- **PR hygiene:** one feature branch per port. Push fixes to the open PR instead of resubmitting.

## 8. Testing matrix (AGENTS.md: testing on one device only gets the port rejected)

- **CFWs:**
  - AmberELEC;
  - dArkOS;
  - muOS;
  - ROCKNIX (Libmali, Panfrost; Adreno optional);
  - Knulli.
- **Resolutions:** 640×480 (the R36S), plus 480×320 (optional), 720×720 (optional) and higher.
- **SoCs:**
  - rk3326 (Mali-G31 MP2, the R36S);
  - rk3566;
  - h700;
  - a133p;
  - Snapdragon 865 and 662;
  - s922x.
- **The R36S is listed** for AmberELEC, ArkOS and ROCKNIX (supported-handhelds page). It's 640×480 with 1 GB.
- **A port that only targets the RK3326 (1 GB)** should say so in `inst` or `desc`, and in `reqs` once the tag names are confirmed.

## 9. Installing on a device

| Method | How | When |
|---|---|---|
| **Autoinstall** (PortMaster installed on the device) | copy the *unextracted* port zip to the `autoinstall` folder, then open PortMaster | normal testing of a release-style zip |
| **Manual** | extract so that `ports/Port Name.sh` and `ports/<portdir>/` exist; refresh the game list (restart EmulationStation) | the device has no PortMaster (a fresh dArkOS: Tools > Install PortMaster first) |
| **SSH** (`scp`) | same targets over the network, with the user's own SSH access | the card stays in the device |

Folders on the device. On a PC with the card mounted, use the drive of the ROMs partition (EASYROMS on ArkOS/dArkOS) in place of `/roms`.

| CFW | autoinstall | ports |
|---|---|---|
| ArkOS / dArkOS | `/roms/ports/autoinstall/` | `/roms/ports/` |
| AmberELEC | `/roms/ports/autoinstall/` | `/roms/ports/` |
| ROCKNIX | `/roms/ports/autoinstall/` | `/roms/ports/` (`/storage/roms/ports/` on the device) |
| muOS | `/mnt/mmc/ports/autoinstall/` or `/mnt/sdcard/ports/autoinstall/` | — |
| Knulli | `/userdata/roms/ports/autoinstall/` | `/userdata/roms/ports/` |

- **Game data** goes to `ports/<portdir>/gamedata/` after installing. It isn't in the zip.
- **Logs:** `ports/<portdir>/log.txt` holds the launcher and game output.
- **Autoinstall fails** usually because the zip was extracted or put in the wrong folder.

## 10. Submitting to PortMaster-New

1. Fork the repo (disable Actions on the fork), clone it (sparse checkout recommended), and run `tools/prepare_repo.sh`.
2. Add `ports/<portdir>/` in the submission layout.
3. Run `python3 tools/build_release.py --do-check`.
   - It checks: required files, directory name == `name_cleaner(name)`, the inner directory name, `port.json` `name`, unique script and directory names, and complete chunks.
   - It doesn't check: screenshot size, licences, gameinfo content, or `port.json` value sets. Use `scripts/pm_lint.py` for those.
4. Run `python3 tools/build_data.py` for files ≥ 90 MB.
5. Run `python3 tools/build_release.py` to build zips into `releases/` for testers (e.g. on PortMaster's Discord).
6. Open a PR from a feature branch. CI checks it, then the PortMaster crew reviews it.

**Submitting is publishing.** It needs the user's explicit go-ahead, the questions in §11 settled first, and the assessment in core/official-port.md. Say in the PR if AI helped write or debug the port (Discord rule 9).

## 11. Open questions for recompiled commercial games (ask the PortMaster crew first)

None of the pages read address ports that ship a **binary recompiled from a commercial executable**
(pcrecomp or xboxrecomp output contains the original program, translated to C). The documented model for
commercial games is "the player supplies the game files" (`rtr: false`). The docs also insist on licences
and permission for everything shipped.

Before submitting any of these ports, the user should ask the PortMaster crew (Discord, or
contact@portmaster.games) whether such binaries are acceptable, or whether the port must instead build or
recompile from the player's own executable. Not every port can do the latter: the NFS builds take ~30 minutes
on a 12-core PC.

Update 2026-12-05: the reference collected from the crew (Part 0, R13) answers the question. A recompiled
commercial game is accepted only when the **translator** ships and runs on the device against the player's own
copy at first launch. A prebuilt translated binary, and any PC-side translation step or desktop tool, are not
accepted. Recomp and decomp ports are also routed to multiverse in some cases (R8, R14). The full check is
core/official-port.md.

Present this as an open question for the user to settle. It isn't legal advice, and it isn't a decision for the agent.
