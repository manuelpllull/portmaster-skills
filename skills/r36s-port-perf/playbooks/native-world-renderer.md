# Native world renderer (hybrid route B)

## Status
- **NFSU2:** not started. Stage 1 (playbooks/far-shell.md) not started.
  - It's the best candidate: the PSP converters (`tools/convert_city.py`, `n2world.py`, `n2formats.py`, `convert_pvs.py`, `convert_mips.py`, `n2cy_bounds.py`, `n2cy_texorder.py`) already convert NFSU2's world, from the Xbox and PS2 discs.
  - The PC layouts must be verified, or the converter fed from the Xbox or PS2 disc, as the PSP generator is.
- **NFSMW:** not started. No converter exists; MW's world format is a later revision.
- **Burnout 3:** not started. The track data is units with per-unit draw lists (`streamed.dat`); no converter exists.
- **Any port:** needs the user's route decision (workflows/route-decision.md).

## Goal
- Draw the static world with a native renderer, from generator-baked cells merged per texture, so the game's per-object world path disappears from the frame.
- Keep the original code authoritative for everything else.
- This is the PSP port's core idea (psp/route.md), applied only where the recomp pays most.

## Evidence
- **The recomps' world path dominates the limiting thread:**
  - MW: the world walk is 43–54% of the game thread, at ~33–46 µs per item over ~570–600 items;
  - U2: the flush path is ~55 µs per item over ~466 draws.
- **The PSP draws NFSU2's whole city with no per-object CPU work:** 64 m cells, batches per texture, original PVS and preculler as data, shells past 180 m. It holds 30 fps on 95.8–98.7% of frames on one 333 MHz core.
- **Cost model:** replacing ~450 items at ~40 µs gives ≈ 18 ms of game thread back, minus the native draws (~20–60 merged draws, ~1–2 ms render, near-zero game thread). Estimate; prove it in stage 1.

## Preconditions
- The user chose route B (workflows/route-decision.md) and accepts that the static world's look is matched by hand.
- Stage 1 (far shell) done: it proves the converter, native draw injection, camera reads and fog/tint matching.
- Memory budget: the converted city is ~530 MB on disk for the PSP (with collision). On the R36S only the drawn blobs are needed, streamed, with a cache target from free memory (PSP memory profiles).

## Steps
1. **Converter** (PC, from the user's disc or game files):
   - for each 64 m cell, near and far blobs **without collision** (the recomp keeps the game's collision);
   - batches per texture, with quantized vertices and per-batch bounds;
   - textures in ETC2 or RGB565/RGBA4444 with alpha-coverage mips;
   - visibility zones and gated sections from the original PVS;
   - first-use texture order and aligned tiles.
   - Reuse the PSP converters' logic; verify each chunk layout on this source.
2. **Classify each original instance** as static (drawn natively) or dynamic: doors, smokeables, lights and flares, animated props, anything the game moves or hides. The PSP keeps those apart with `city_owners.py`, `convert_worldanim.py`, `convert_smokeables.py` and `convert_lights.py`.
3. **Runtime renderer:**
   - streaming on a worker core (rings around the camera);
   - per-frame cell selection by visibility zone and frustum;
   - draws merged per texture, with one or two GLES programs (prelit colour, texture, fog, wet-road term);
   - submitted on the render thread before the game's draws, sharing the depth buffer.
4. **Suppression:** in the game's walk or flush, skip the items that belong to static world sections. Keep every dynamic item, car, particle, shadow, reflection and HUD element. It's a switch, so the original path stays one flag away.
5. **Look matching:**
   - read per frame the fog, tint, time of day and weather the game sets;
   - match material classes (opaque, alpha-test, blend, decal, wet);
   - compare screenshots at fixed spots in both modes.
6. **Extend coverage** from far cells (stage 1) inwards to the near ring, measuring at each step.

## Toggle and logs
- `*_NATIVE_WORLD=0|1|2`, with stages: `far`, then `all`; `2` draws both, tinted, for alignment.
- `[… NWORLD]` every 120 frames: cells resident and drawn, draws, triangles, stream loads, failures, resident MB, game items suppressed.

## Acceptance
- Device, fixed scenes, ≥ 3 runs:
  - game-thread ms falls by roughly suppressed items × per-item cost;
  - % of frames on time rises;
  - no new hitches from streaming (HITCH file causes stay flat).
- Screenshots at fixed spots show no missing objects or holes the user objects to.
- Simulation unchanged: same race outcomes in scripted runs (the recomp still owns them).

## Risks and rollback
- **Look mismatch:** materials, lighting and wet roads. Mitigation: stage by distance, mode 2 alignment, user review.
- **Misclassified dynamic objects** (things that move, break or animate drawn as static). Mitigation: the PSP's ownership lists; anything uncertain stays on the game path.
- **Memory pressure:** streaming budget, watch major faults.
- **Rollback:** `*_NATIVE_WORLD=0`.

## Record
- Backlog: a route entry, plus a row per stage with the measured savings.
- The port profile's "Route" note and playbook status.
