# Burnout 3: Takedown, PS2 static recomp: `burnout3-r36s`

Snapshot 2026-11-11. Current state lives in `games/burnout3/port/r36s/README.md` and the engine's
`games/burnout3/docs/PERFORMANCE_PLAN.md` (PC numbers). A sibling of the Xbox port
([burnout3-takedawn.md](burnout3-takedawn.md)): same game, different binary and route.

## Route
B (hybrid), chosen by the user 2026-11-12: native GLES drawing and native audio, game logic stays
recompiled (plan: `games/burnout3/port/r36s/NATIVE_PLAN.md`). The engine models the PS2's hardware (EE,
VIF1/VU1, GS, IOP, SPU2) around the lifted game code, so a frame is several busy threads. RenderWare's
"draw calls" are VU1 batches (sky2 pre-instances models as VIF packets): ~1,200 a race picture.
The readable decomp is ~17% of code bytes: no base for route C.

## Stack
- Port type: engine-preserving static recompilation of `SLUS_210.50` (NTSC-U only) by
  `ps2-port-engine` (submodule `engine/`, pinned `606a451`, with local edits). `lift.py --structure
  --emit` makes `src/lifted` (~57 MB C++); `derive.py` (readable source) is not needed for the build
  and failed on this machine (2026-11-09).
- VU1 microprograms compiled ahead of time from a manifest (`build/vu_programs.txt`), recorded with
  `--vu-interpret --vu-record`. A manifest recorded from a build with compiled VU code misses entry
  points (the 2026-11-10 one compiled ~53% of a race picture's pairs).
- Graphics: the engine's GS renderer is Vulkan 1.1+ (or D3D11 through a layer). **The R36S has no
  Vulkan device** (device log 2025-09-03 device clock: `SDL_Vulkan_CreateSurface` fails). Today the
  device runs the **software GS** with SDL3's opengles2 renderer as presenter. A GLES 3.1 GS memory
  module (decode, CLUT, transfers, shuffle) exists in `port/r36s/gles`, not wired into the bridge.
- Audio: SPU2 modelled in host C (~a third of the EE thread on PC), SDL ALSA.
- Build: Docker `ps2port-r36s` (clang 19 cross, aarch64) and `ps2port-r36s-legacy` (Debian 10
  sysroot, max GLIBC_2.27). `port/r36s/build-game.sh`; `B3_BUILD_DIR`, `B3_GAME_OUTPUT`,
  `PS2HOST_LTO`, `B3_LTO_JOBS`, `B3_R36S_PLAIN_FLAGS=1` (no hidden/no-plt/no-PIE flags).
  BUILDINFO records flags, LTO, VU manifest hash, max glibc, engine revision.
- Package: private device zips (`burnout3-ps2-device-test.zip`: **Burnout 3 PS2 Test**, **Burnout 3
  Race Profile**; `burnout3-vu-device-test.zip`). The launcher sets CPU and GPU governors to
  `performance` and restores them (`BURNOUT3_R36S_GOVERNOR=0`: off) — on by default, approved by the
  user 2026-11-11.

## Where a frame goes
- **Device (software GS, frontend and intro, no race):** 10–26 fps; EE thread 98–100% busy, GS thread
  60–73% busy, VIF1 worker ~0%. No race on the device yet.
- **PC (i7-13620H, crash pile-up at 60, 1x):** ~1.1 cores; VIF1/VU1 worker ~32% and GS thread ~33% of
  a core; ~1,870 draws, ~190–290 render passes per race picture (Vulkan). Desktop only.
- **Estimate (not measured):** A35 ≈ 7–14× slower per thread than the PC's P-core → VU1 38–75 ms and
  GS model 39–78 ms per picture before any GPU cost. Mali per-draw cost (~22–34 µs, NFS) × ~1,870
  draws = 41–64 ms on a renderer thread.
- **QEMU only:** the CPU rasteriser dominates boot screens (~17× slower with it than with
  `PS2HOST_GS_NO_RASTER=1`). Not an R36S number.
- The race runs half rate on the R36S (`BURNOUT3_R36S_30HZ=1`: the game's own two ticks a picture);
  below 30 it slows down (two ticks is the most the game has).

## Key functions and data
| Address / symbol | What | Native? |
|---|---|---|
| `0x00102EA0` sceGsSyncPath | EE waits for VIF1's worker | host |
| `0x001F4290` / `0x00132F48` | half-rate request and the race's ticks per picture | port override (`sixty_fps.cpp`) |
| VU1 program `2678EB26` (entry 1548) | 14–21% of VU1 in every scene (PC) | candidate for a native rewrite with verify (Burn3's idea) |
| `0x001F24E0` | RenderWare packet wait (idle loop) | host sleep |

## Switches and logs
| Switch | Meaning | Default |
|---|---|---|
| `--frame-times N` | per-N-blank line: fps, blanks lost, EE idle %, VIF1/GS busy % | launchers: 120 / 60 |
| `PS2HOST_GS_NO_RASTER=1` | software GS keeps state, fills no pixels (measure only) | off |
| `PS2HOST_GS_FAST_RASTER` | software GS shortcuts (exact) | 1 in the launcher |
| `PS2HOST_SDL_SKIP_REPEATS` | don't re-present unchanged scanouts | 1 |
| `BURNOUT3_R36S_30HZ` | race at the game's half rate | 1 |
| `--vu-bench FILE` / `--vu-snapshot` | VU1 replay timing (`run-vu-bench.sh`) | — |
| `PS2HOST_PROFILE=file` | timeline (Chrome trace) | off |
- The sampler (`--sample*`) is Windows-only: on the device use `--frame-times`, `fault_watch.sh`
  (in the package) and `/proc/<pid>/task/*/stat`.

## Done
| Change | Switch | Evidence |
|---|---|---|
| ARM build flags: no canaries, hidden, no-plt, non-PIE | `B3_R36S_PLAIN_FLAGS=1` off | QEMU boot identical (32,648 primitives to frame 400); not measured on the device |
| ThinLTO | `PS2HOST_LTO` | `.text` 83.7 MB → 125.3 MB (inlining; VU blocks ~19 MB either way). Device A/B pending (race profile) |
| Native GLES GS renderer (`port/r36s/gles/gles_renderer.cpp`, `ps2gpu::GsRenderer` on GS VRAM on the GPU; in-game window presenting on the GS thread) | `PS2HOST_RENDERER=gles` (+`--gpu`) | Mesa replay of race frame 12201 matches Vulkan (593 px, edges); framebuffer + ARM depth fetch: draws 6,245 → 1,697 a picture, byte-identical. Not on the device yet |
| VU1 manifest re-recorded with the interpreter (race, car_select, crash, road_rage, splitscreen) | `build/vu_programs.windows-67.txt` is the old one | 67 → 100 programs; ARM VU bench state hash = x86 interpreter `DFABC2F16FF7727E` (QEMU) |

## Open
| Item | Expected saving | Effort | Trade-off? |
|---|---|---|---|
| Device race profile + VU bench | the decision data | user runs 2 zips | no |
| Device numbers for the GLES renderer ('Burnout 3 Render Bench': cpu, gles, gles-plain, gles-null) | the gate | user runs | no |
| GS model + bridge per primitive: 12.2 ms a race picture on the i7 with nothing drawn (`PS2HOST_GLES_NULL=1`) | likely 70–120 ms on the A35: must be bypassed (GIF fast path, then VU1 output straight to the renderer) | weeks | no |
| `-O2` vs `-O3` on the device (after the LTO A/B) | I-cache, unknown | build A/B | no |
| PGO trained on the x86 Linux build (same sources, as Android does) | ~10–12% CPU on PC | medium (Linux PGO plumbing) | no |
| Hot-code block (playbooks/hot-code-layout.md) | flat-profile I-cache/iTLB | low | no |
| Native VU1 program 2678EB26 with verify | ~14–21% of VU1 | high | no |

## Tried and dropped
- `__restrict` on every lifted function's `lifted::Context&` (registers kept in host registers across guest stores): x86 scripted race 59.4/59.8 s → 60.1/60.1 s, pictures identical. No gain; reverted (2026-11-12).
- The PC's tried-and-dropped list is in `PERFORMANCE_PLAN.md` (VU clamp-free bodies, GS split, …).

## Packaging (PortMaster)
- Device-test launchers only (`games/burnout3/port/r36s/*.sh`: PS2 Test, Race Profile, VU Test, Render Bench…) in private zips; no PortMaster package yet. Use workflows/portmaster-package.md and templates/portmaster/ when it gets one.

## Playbook status
| Playbook | Status here |
|---|---|
| native-world-renderer | n/a until the GS path exists on GLES |
| retarget-native-engine | n/a |
| portmaster-conformance | see Packaging above |
| far-shell | n/a |
| adaptive-distance | n/a (no quality loss: user's rule for Burnout 3) |
| hot-code-layout | not started |
| vblank-pacing | race at 30 (2 vblanks); log the panel rate |
| memory-and-swap | `fault_watch.sh` in the race profile; measure |
| reflection-rate | n/a (quality) |
| io-readahead | measure (disc image on SD, 2.7 GB) |
