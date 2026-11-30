# Retarget a native engine to the R36S (route C′)

## Status
- **NFSU2:** possible only if the PSP engine's source (`psp-viewer/*.c`) is available. It isn't in `pessoal-nfsu2-psp-beta`, which ships only the EBOOT and the generator. **Ask the user.**
- **NFSMW and Burnout 3:** no native engine exists. This playbook doesn't apply (route C would be a new engine).

## Goal
Run the existing native engine on the R36S, so the game gets the PSP route's speed (psp/route.md) with a
bounded porting effort, keeping its data generator.

## Evidence
- The PSP engine holds 30 fps on 95.8–98.7% of frames on a 333 MHz MIPS core with 24–52 MB.
- The R36S has several times the CPU per core, four cores, ~10× the memory and a far stronger GPU feature set, so the engine would have large headroom at 640×480.
- **It inherits the engine's fidelity gaps** (`KNOWN_ISSUES.md`: handling ~88% of the PS2 turn rate in a measured case, 2D horizontal collisions, open career and menu items).

## Preconditions
- The engine source and the right to use it in this port.
- The user accepts that this is the PSP port's game, not the original code: different fidelity guarantees from the recomp.
- A plan for the two NFSU2 R36S builds to coexist (or for one to replace the other) is the user's call.

## Steps
1. **Platform layer:** `sce*` I/O, threads, timers, power and controls → POSIX, SDL2 and evdev.
   - Memory profiles: replace the PSP-1000 / extended detection with the R36S budget.
2. **Graphics:** GU → GLES 2/3. The vertex formats map directly:
   - s16 positions with per-batch scale → `GL_SHORT` normalized;
   - u16 UVs → `GL_UNSIGNED_SHORT` normalized;
   - 5650 colour → convert in the generator to RGBA8 or keep as packed shorts.
   - Strips can stay; they're fine on Mali. Turn culling on where winding is consistent (the generator can emit lists).
   - **Undo the PSP-only workarounds** (psp/hardware-workarounds.md):
     - near-plane tessellation (generator option);
     - CLUT8 → ETC2/RGB565 (generator option);
     - 16-bit depth bias;
     - sky-first ordering.
3. **Media:** the Media Engine MP3 and sceJpeg movie paths → minimp3/libjpeg-turbo, or the original 640×480 movies through a software decoder. The panel is 4:3, so the movies fit 1:1.
4. **Generator:** add an R36S output profile: texture caps doubled (city 128, cars 256), ETC2/RGB565, no near-plane tessellation, 640×480 HUD layouts (the originals are 4:3).
5. **Build:** aarch64 cross toolchain, PGO + LTO + `hot.ld` (as the PSP release does).
6. **Parity:** the NFSU2 recomp is an **oracle**. Compare handling runs, AI pace and career rules against it on the same device.

## Toggle and logs
- Keep the PSP engine's telemetry (frame log, `viewer-stats.json`, vblank histogram, memory profile, popin, stream).
- A platform `#define` selects the PSP or R36S backend.

## Acceptance
- 30 fps on ≥ 98% of frames on the PSP's benchmark routes (4101, Outer Ring, University Hill) on the device.
- Parity checks against the recomp within the PSP port's accepted bounds.
- The user's sign-off on look and feel.

## Risks and rollback
- Fidelity gaps become visible next to the recomp.
- Two NFSU2 ports to maintain.
- Licence and attribution terms of the engine and its third-party code (`THIRD_PARTY.md`).
- Rollback: the recomp remains.

## Record
The port's backlog and profile: a route entry, the retarget milestones, and the parity results.
