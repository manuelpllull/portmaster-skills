# The method: find the limiting path, count its units, remove units

This applies to any port that runs a game's original code on the R36S, whether as a static recompilation
(pcrecomp, xboxrecomp, N64Recomp-style), a decompilation, or a source port. Port-specific numbers are in
`ports/<port>.md`.

## 1. Find the limiting path

A frame ends when the slowest of its pipelines finishes. On these ports the candidates are:

| Path | Typical owner | How to see it |
|---|---|---|
| Game / simulation thread | the original main loop: simulation, scene walk, draw submission | thread CPU vs wall per frame; wall-clock stacks |
| Graphics translation | D3D9 → GLES layer, NV2A push-buffer walker → GLES, a decomp's renderer | render or executor thread CPU; driver time per draw |
| GPU | Mali-G31 | GPU busy %; time the presenter waits for the GPU |
| Audio / DSP | software mixer, emulated APU/DSP | sound thread CPU; game-thread waits on audio locks |
| I/O and memory | streaming reads, page faults, swap | storage KB per frame, major faults, hitch causes |
| Synchronisation | guest locks, fences, a global machine lock, vsync | wait breakdowns ("sync", "machine", "cs", fence polls) |

- **Identify it from device data before proposing anything.** An idle path that "looks slow" doesn't matter.
- Recorded states:
  - The NFS recomps were game-thread-bound, with the GPU 30–40% busy.
  - Burnout 3 at its first device trace was bound by CPU work around submission: executor busy 543 ms of a 1369 ms frame, idle 826 ms waiting for submissions.
  - The state moves as work lands, so re-check after each step.

## 2. Find the unit of work on that path

Express the cost as **units × cost per unit**, so that every idea can be estimated in milliseconds:

- **Per object or item** on a draw path. NFS: ~33–55 µs game thread per world item.
- **Per draw call** in the driver. NFS: ~22–34 µs of Mali driver time.
- **Per texture upload or decode.** Burnout: ~700 uploads per 60 race frames before its texture cache fix, then 0–1.
- **Per pass or state application** in an effect framework (D3DX BeginPass ~29 µs).
- **Per sample, voice or DSP step** in audio.

Then classify each idea:

1. **Removes units** (cull, cache, merge, replay, skip unchanged work). Usually the biggest win.
2. **Makes each unit cheaper** (native rewrite of a hot function, PGO, code layout, SIMD).
3. **Moves units off the limiting path** (another core, worker threads, async upload). Only helps if they don't then block the limiting path.
4. **Lowers the target** (cap, resolution, detail). A trade-off the user must approve.

## 3. Estimate before building

saving ≈ units removed × cost per unit on the **limiting** path, minus what the change adds.
See core/cost-model.md. If the estimate doesn't move the p90 frame below a vblank boundary
(33.3 ms at 30 fps), the visible gain will be small, whatever the average says.

## 4. Preserve behaviour

These ports are valued because they *are* the original game.
- A performance change mustn't alter simulation results, visuals or timing unless the user accepted that specific trade-off.
- Every native replacement needs a differential check against the original code (core/recomp-patterns.md).
- Every runtime change needs an off switch.

## 5. Measure on the device, record, re-plan

Emulators and desktop software GPUs predict correctness, not R36S speed (core/measuring.md). Record each
result in the port's backlog with its spread and its switch. Then go back to step 1: the limiting path may
have changed.
