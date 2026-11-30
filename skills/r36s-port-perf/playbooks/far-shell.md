# Far shell behind a distance cut

## Status
- **This is stage 1 of the hybrid route** (playbooks/native-world-renderer.md). It's worth doing on its own, and it proves the converter, native draw injection and look matching that the full renderer needs.
- **U2:** `NFSU2_DRAW_DIST` exists in `world_cull.c`. It's off by default and only counts. The GLES fog fades to opaque before the cut. There's no shell.
- **MW:** `NFSMW_DRAW_DIST` with `NFSMW_CULL_KEEP_PX=24` in `native_cull.c`. A hard 200 m cut was measured and rejected because the skyline disappears. There's no shell.
- **Burnout 3 (Takedawn):** the track data already has low-detail stream units beyond 4 units, and far groups and backdrops (ports/burnout3-takedawn.md). Not a first target while races run at ~1 fps.
- **Other ports:** check whether the original data has LOD sections or low-detail streams first, and whether the engine's own visibility already removes far work (core/method.md).

## Goal
Keep far objects out of the game's per-object path (walk, effect setup, draw), and draw the distant scenery as a few
pre-merged native draws, so a distance cut's savings come without losing the skyline. This is generic to any engine-preserving port whose
limiting path pays per object. NFS details below are the worked example.

## Evidence
- **MW T1** (backlog): a hard draw distance saves **~150 draws, −6–8 ms game thread, −5–6 ms render**. The emulated opening race went from 557 to 413 draws at 200 m.
- **Cost model:** ~150 items × ~40 µs ≈ 6 ms game; ~150 draws × ~34 µs ≈ 5 ms render.
- **PSP:** detail ends at 180 m. Past it, the original **LOD sections (n + 20)** are drawn out to ~650 m in 256 m tiles.
  - Vertex clustering (walls on a 12 m grid, up-facing triangles on 32 m) took **294,708 → 30,896 triangles** for the same pixels.
  - Cutting at load cost 4–14 points of on-time frames, so everything is baked offline (psp/visibility-and-distance.md).

## Preconditions
- A device profile showing the world walk as a major share of the game thread (U2 `sub_005CF150` path; MW `0x006E0200`: 43–54%).
- Counts of items beyond candidate distances on the benchmark routes (`NFSU2_DRAW_DIST=0` counting; `NFSMW_CULL_STATS=1`).
- The user agrees the visual change is acceptable in principle (workflows/tradeoff.md).

## Steps
1. **Pick D.** Find where the items beyond D are many but the near scene is intact (PSP 180 m; MW measured 150–200 m). Record the counts per route.
2. **Converter (offline, PC, Python):** produce `shell-<track>.bin` from the user's PC game files.
   - Read `TRACKS/L?RA.BUN` and `STREAML?RA.BUN`: section objects, instances, the PVS chunk and its LOD offset.
   - Start from the PSP readers (`tools/n2world.py`, `tools/n2formats.py`, `tools/convert_shell.py`). They read **Xbox** layouts: verify every chunk layout on the PC files before trusting it. MW is a later format revision, so treat it as new work.
   - For each 256 m tile:
     - take the LOD-section instances, `_1B_` models (else `_1A_`), and bake them to world space;
     - cluster the vertices (walls on 12 m, up-facing triangles on 32 m);
     - merge batches per texture, with textures ≤ 64 px (ETC2 or RGB565);
     - store per-batch bounds, prelit colour and quantized positions (s16 with origin and scale).
   - File layout: tiles in Morton order, 4 KiB aligned, plus an index.
   - The converter runs at install time (like the PSP generator) or as a build step. Never ship game-derived data.
3. **Runtime load:** at track load, read the shell into a few GL buffers on a worker thread. Log the bytes and tiles.
4. **Runtime draw:**
   - Each frame, select the tiles in [D − overlap, far] and the view frustum.
   - Queue them as **native draws** on the render thread (the way `nfsD3dDrawInstanced` injects work), with one small program: position, UV, prelit colour, fog. No D3DX, no game-thread work beyond selection.
   - Draw after the game's opaque world, before transparent geometry.
5. **Match the look.** Take the fog colour and density, time-of-day tint and exposure from the values the game sets for its world shader each frame.
   - U2 is always night, prelit and fogged: straightforward.
   - MW's shaders ignore the GLES fog and use day lighting: find the constants its world effect uses.
6. **Turn on the cut at D.** Keep the overlap band so there's no gap at the seam.
7. **Leave on the game's path** everything animated or interactive (doors, knock-over props, traffic lights, flares, cars).

## Toggle and logs
- `*_FAR_SHELL=0|1|2`: `2` draws the shell *and* the game's far items, the shell tinted, to line them up.
- `*_DRAW_DIST` stays independent, so the cut and the shell can be measured separately.
- Log `[NFSU2 SHELL] tiles a/b drawn, N draws, T triangles, load X ms, Y MB` every 120 frames.

## Acceptance
- Device, fixed routes, ≥ 3 runs each:
  - game-thread ms falls by roughly the cost-model estimate (removed items × per-item cost);
  - render-thread ms doesn't rise by more than the shell's draws × driver cost;
  - % of frames on time improves (`scripts/perf_log.py compare`).
- Side-by-side screenshots at fixed spots (shell 0/1/2): skyline present, no seams or holes the user objects to.
- No new hitches at track load (HITCH lines).

## Risks and rollback
- **Look mismatch** (fog, tint, missing landmarks that aren't in the LOD sections). Mitigation: mode 2 for alignment, and the user's review.
- **Layout assumptions** from the Xbox readers. Mitigation: a structural self-check in the converter (counts, bounds) and refusing unknown versions.
- **Memory:** the shell is a few MB. Check MemAvailable and swap in the PERF line.
- **Rollback:** `*_FAR_SHELL=0` and `*_DRAW_DIST=0` restore the original behaviour exactly.

## Record
- Backlog "Done" row: draws, game and render ms per route (with spread), D, shell size, and the screenshots' location.
- Update ports/nfsu2.md or port-mw.md, and the status table in playbooks/README.md.
