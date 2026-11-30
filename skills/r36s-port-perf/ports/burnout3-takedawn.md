# Burnout 3: Takedown ("Takedawn"): `takedawn-r36s`

Snapshot 2026-11-05, from `ports/r36s/OPTIMIZATIONS.md`, `SEVEN-IMPROVEMENTS.md`, `NATIVE-PORT.md`,
`README.md` and `docs/draw-distance.md`. Those files are the current state; this profile can be stale.

## Route
- **Today:** route A, early: ~1369 ms per frame on the last device trace, mostly waiting for submissions.
- Route questions come after the limiting path is understood on the device.
- Route B would need a converter for its track units (`streamed.dat`).

## Stack
- **Port type:** engine-preserving. It's a static recompilation of the NTSC-U Xbox `default.xbe` (SHA-256 `9f497acd…`) with **xboxrecomp** (`xenophobentx/xboxrecomp`, `takedawn` branch, pinned commit).
- **Pipeline:** `regen.sh` runs xbe_parser → disasm → func_id → abi_analysis → recomp, producing `src/game/recomp/gen/*.c` (~29 files).
- **Seeds:** `config/seed_functions.json`.
- **Overrides:** `src/game/recomp/recomp_manual.c`. R36S runtime additions are in `ports/r36s/runtime/*`, applied by `apply_runtime.py` and `patch_generated.py`.
- **Kernel HLE:** the 147 Xbox kernel imports. Xbox memory is mapped at the original addresses, and x87 precision control is emulated (the title runs at 24-bit).
- **Graphics:**
  - the NV2A push buffer is walked and translated by an **experimental OpenGL ES 3 backend** (`nv2a_pb_gles.c`, `nv2a_gles_shaders.c`, `fb_present_gles.c`);
  - KMSDRM;
  - the desktop builds use Metal or Vulkan, with a software rasteriser as reference.
- **Audio:** the Xbox APU is modelled in host C (voice processing, plus a DSP interpreter for effects). Native fast paths in `apu_*.h`.
- **Video:** WMV2 / XMV decoding, with a native YUV conversion.
- **Build:**
  - `python ports/r36s/build.py "<disc folder>" [--toolkit …] [--install <SD>/ports]`;
  - Docker with a Debian 10 / glibc 2.28 baseline;
  - bundles SDL2 and OpenSSL 1.1;
  - `BUILDINFO` records the source and toolkit revisions, exe hash and max glibc symbol;
  - `takedawn.aarch64.debug` sits next to the stripped binary.
- **Launcher:** `package/Takedawn.sh` + `takedawn.cfg`. It sets the `RECOMP_*` environment:
  - `RECOMP_PB_BACKEND`, `RECOMP_RASTER_THREADS`;
  - `RECOMP_PRESENT_VSYNC`, `RECOMP_PRESENT_PACING=sleep`, `RECOMP_PRESENT_SPIN_LEAD=0`;
  - `timer_spin_us=0` (the 600 µs vblank spin tail disabled);
  - `RECOMP_RENDER_SCALE=1`, nearest filter, AA off, widescreen off.

## Where a race frame goes
- **Device (2026-11-03 trace, last 30 s):** **1369 ms per frame (~0.7 fps)**.
  - Executor busy 543 ms (326 drawing, 21 presenting) and idle 826 ms **waiting for submissions**.
  - Executor CPU 528 ms.
  - So the busy part is CPU work in the translation path, and the rest is the guest not submitting.
  - The overall CSV average of 6.70 fps included menus and boot. **Not a race measure.**
- **Desktop CPU profile** (gperftools, Mesa llvmpipe, scripted race; host hot spots only):
  - texture decode was 25.3% of samples → ~2% after block decoding and the cache fix;
  - draw handling 46–47 → 24–26 ms per frame;
  - new uploads per 60 late-race frames ~700 → 0–1;
  - swizzled writeback 10.6% → 1.8%.
- **The first measured device boundary** in `NATIVE-PORT.md` is audio synchronisation, from main-thread stacks.
- **No sustained 30 fps has been established. Most changes still await a device measurement.**

## Visibility and distance (docs/draw-distance.md)
- **Scenery:** per track unit, a precomputed list of 17 units to draw (`streamed.dat`; `sub_0019D100` ≈ PS2 `CB3StreamedTrack::UpdateStreamPVS`).
  - Units within 4 of the camera's use the full-detail stream, further ones the low-detail stream.
  - A frustum test per unit and mesh follows.
  - This is data, so it can't be raised by a patch. The PSP verdict is **E**.
- **Far scenery and backdrop:** render flag 1, groups in the unit record. A far-shell analogue already exists in the data, as the low-detail stream units.
- **Prop model switches:** per prop type, a switch distance and a draw distance in the static track. The `graphics.scenery_detail` switch exists.
- **Vehicle LOD distances:**
  - race cars: 15/30/60 m (`0x4D61D8`…);
  - traffic: 20/80 m (`0x4D61E4`…);
  - switchable through `graphics.vehicle_detail`.
- **Traffic:** drawn within 275 m, at most 32 vehicles per view. Left alone, because the same 275 m drives simulation liveness.

## Switches (environment, read at start)
| Switch | Effect |
|---|---|
| `RECOMP_R36S_NO_XMV_FAST=1` | XMV YUV converter back to generated code |
| `RECOMP_R36S_NO_CULL_FAST=1` | the eight-corner visibility classifier `sub_001B23F0` back to generated code |
| `RECOMP_GLES_NO_BATCH=1` | no batching of adjacent draws |
| `RECOMP_GLES_NO_PACKED=1`, `RECOMP_GLES_NO_GEOMETRY_CACHE=1`, `RECOMP_GLES_INDEX32=1` | packed vertex uploads, exact geometry reuse, 16-bit indices: off |
| `RECOMP_R36S_APU_PHYS_FAST=1` | opt-in audio physical-address fast path (not on the SD) |
| `RECOMP_R36S_NO_VIDEO_NATIVE=1` | native video off (`TAKEDAWN_NATIVE_VIDEO=0`) |

## Done (validated in differential tests; device gain pending unless stated)
- **Fence poll** at `0x00351710`: yields only on the incomplete-fence back edge.
- **Native SIMD** `sub_001B23F0` (visibility): 20,000 differential cases.
- **Native SIMD** `sub_002CD892` (XMV YUV420): 4,000 cases.
- **Draw batching** (merges < 1% of submissions in a race).
- **Uploads:**
  - packed vertex uploads;
  - exact geometry reuse;
  - unchanged uniform blocks skipped;
  - redundant program binds skipped;
  - 16-bit indices.
- **Textures:**
  - DXT block decode;
  - depth-only FBO for depth clears;
  - a 1024-entry, 16-way texture cache with a 96 MiB budget;
  - per-axis swizzled writeback;
  - full-clear alias skip.
- **Presenter scale fix:** the device had shown a zoomed quarter of the image.
- **Push-buffer** texture-register range bypasses the VSH state decoder.

## Open (`SEVEN-IMPROVEMENTS.md`, `OPTIMIZATIONS.md`)
- GPU readbacks and synchronisation.
- Native hot game functions (not identified yet).
- More DSP effect acceleration.
- GPU video colour conversion.
- Shader simplification.
- GPU streaming rings and fences.
- Dirty-page tracking.
- Lower internal resolution.
- PGO.
- Scene or simulation reductions (trade-offs).

**Constraint from the user:** preserve graphical quality, and validate on ARM64/QEMU plus rendering
regressions before replacing the installed candidate.

## Packaging (PortMaster)
- `ports/r36s/package/` (Takedawn.sh, takedawn.cfg, port.json, README.txt). `build.py --install <SD>/ports` copies the program; game data in `ports/takedawn/gamedata/Burnout 3 Takedown/`.
- The launcher uses `$ESUDO`, sets governors, has a trap and 264 lines; no `$GPTOKEYB` or `pm_finish`; README.txt instead of README.md; no screenshot, gameinfo.xml or licenses (playbooks/portmaster-conformance.md).

## Playbook status
| Playbook | Status here |
|---|---|
| portmaster-conformance | see Packaging above |
| far-shell | Low-detail stream units already exist in the data. Not a first target until the race is near 30 fps |
| adaptive-distance | `graphics.scenery_detail` / `vehicle_detail` exist as static switches; adaptive not started |
| hot-code-layout | not started; PGO listed as future work |
| vblank-pacing | the launcher uses sleep pacing, no spin; check the cap divides 60 |
| memory-and-swap | 96 MiB texture budget; check the launcher and major faults |
| reflection-rate | the car's reflection cube renders 0.1–200 m; rate untested |
| io-readahead | not measured |

## Tools
- `ports/r36s/perf-report.py <frametime CSV>`: guest flips per frame.
- `tests/profile-cpu.sh`: desktop gperftools CPU profile of a scripted race.
- `tests/arm-profile-background.sh`, `tests/guest-fast-test.py` (differential tests, cross-compilable).
- `tests/container-test.sh`: GLES rendering regressions under Mesa.
- The skill's `scripts/fault_watch.sh` works on the device. `scripts/hot_layout.py` / `profile_report.py` need pc samples in `<pc hex> <tid>` lines; convert other profilers' output to that format first.
