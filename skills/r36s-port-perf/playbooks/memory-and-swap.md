# Keep swap out of races

## Status
- Both launchers add a 512 MB swapfile on the SD card when swap is under 256 MB.
- The PERF line already logs major faults per frame, swap MB, MemAvailable and GL texture MB.
- Alpha DXT textures stay RGBA8.
- **Burnout 3:** a 96 MiB decoded-texture budget (1024 entries, 16-way). Check the launcher for swap and the log for faults.

## Goal
No pages coming back from the SD card while driving. Each one is a card read on the game thread: a hitch
that the frame profile doesn't explain.

## Evidence
- **PSP:** ~3.5 ms per card command, whatever its size.
- **PSP policy:** boot-time memory profiles and graceful fallbacks, never swap (psp/frame-control-and-build.md).
- **Recomps:** ~550–650 MB usable. RSS was ~800–900 MB in the emulator with 342 MB of huge pages, so the device numbers must be checked.

## Preconditions
A device log of a full race with the PERF lines.

## Steps
1. **Measure:** run `scripts/perf_log.py summary race.log --from-frame race`.
   - Look at major faults per frame, swap MB and MemAvailable.
   - HITCH lines whose largest part is `file` or `sync` while swap is in use are suspects.
   - On the device, `scripts/fault_watch.sh` gives a per-second view including swap-ins.
   - **If major faults are ~0 during driving, stop here.** Memory isn't the problem.
2. If faults show, find the resident set: RSS vs GL textures vs CPU copies (PERF line), and the guest heap.
3. Cut texture memory first, cheapest first:
   - a. **Drop the top mip** of world textures ≥ 256 px. At 640×480 they're minified anyway, and it saves ~75% of their memory. This is visual: ask the user.
   - b. **RGBA4444** for DXT1-with-alpha and DXT3 sources (16 → 2 bytes/texel from RGBA8's 4).
   - c. **ETC2/EAC transcode** on the existing DXT decode workers (ES 3.x mandatory formats). Watch load time.
4. Only after measuring: `vm.swappiness`, or `mlock` of the hot code block, in the launcher. These are system settings: make them optional, restore them on exit, and ask the user.

## Toggle and logs
- `*_TEX_TOPMIP_DROP=0|1`, `*_TEX_ALPHA_FORMAT=rgba8|rgba4444|etc2`.
- PERF already reports textures GL MB and faults.

## Acceptance
- Device: major faults per frame ~0 and swap-ins ~0 during races on all routes.
- HITCH count is down (`perf_log.py compare`).
- The user accepts any texture-quality change at fixed spots.

## Risks and rollback
- Visible blur (top-mip drop), banding (4444), slower loads (ETC2).
- Each step has its own toggle back to the current format.

## Record
Backlog row: faults per frame, swap, RSS and texture MB before and after; which steps were enabled.
