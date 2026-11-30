# Most Wanted: `nfsmwpc-recompiled-r36s`

Snapshot 2026-11-05. Much of the R36S work is **uncommitted in the working tree**. Check `git status`
and `docs/R36S_OPTIMISATION_BACKLOG.md` before assuming anything is merged.

## Route
- **Today:** route A.
- **Route B** would need a new MW world converter.
- **The plateau signal holds:** the backlog estimates that a steady 30 fps needs N1 plus most of N2–N7. So put the route question to the user (workflows/route-decision.md).
- No route decision recorded yet.

## How MW differs from U2 (why U2 code rarely ports as-is)

- **Effects run through the lifted `d3dx9_26.dll`**: a separate module, a different D3DX build from the one linked into `SPEED2.EXE`.
  - Only the `Set*Value` functions match (similarity 0.92–0.97). `BeginPass` and the evaluator don't.
  - U2's `fx_cache.c` doesn't map over.
- The scenery walk, draw list, model submit and HUD are different code. `match_funcs.py` similarity is 0.19–0.62.
- **MW's world shaders ignore the GLES fog**, so a distance cut shows as a hole in the sky.
- MW sends ~1.3–1.8× U2's draws in the emulator, because U2's group replay and instancing aren't wired for MW.

## Where a race frame goes (device, 2026-10-30 → 11-04)

- **14–20 fps**, 450–770 draws per frame, GPU 30–40% busy.
- Game thread **40–70 ms wall**. That's the limit.
  - The render pass `0x006E7220` takes 65–68%.
  - Within it, the world draw-list walk `0x006E0200` takes 43–54%: ~570–600 items at ~33–46 µs each.
  - HUD `0x005BE800`: 5–6%.
  - Simulation `0x00631780`: 19% (physics `0x0066FBA0`: 3.8%).
- Game-thread CPU self time:
  - game lifted code 45% (flat; the hottest function is 3%);
  - **d3dx9_26 31%**;
  - runtime glue ~15%.
- Render thread 25–37 ms CPU: Mali driver ~66% (~34 µs per draw, ~7 GL calls per draw).
- Device build fa808e80 (11-01): the walk is ~18 ms of a ~40 ms game thread.
  - D3DX inside the walk ~11.5 ms: fast items' CommitChanges 4.7 ms (~24 µs each), BeginPass 3.9 ms (~29 µs each), other 3 ms.

## Key addresses

| Address | What |
|---|---|
| `0x006E7220` → `0x006DE300` | render pass |
| `0x006E0200` | world draw-list walk (lead for U2's `world_cull.c`, similarity 0.29); native in `world_walk.c` |
| `0x006C6D10` | texture set |
| `0x006C8000` | per-item WorldViewProj / WorldView / World and lighting setters |
| `0x006C7420`, `0x006C76E0` | lighting setters (material types 2 and 4) |
| `0x006CF2B0` | frustum test (`native_cull.c`; planes at `[[view]+0x140]`) |
| `0x00729640` | scenery walk (lead for U2's `sub_005D6700`, 0.54) |
| `0x00C07C7C` | d3dx9_26 `BeginPass` |
| `0x00C06D2D` | apply one state assignment |
| `0x00C061DC` | evaluate one state |
| `0x00C036A4`, `0x00C00C68` | preshader input gather and VM (native in `preshader.c`) |
| `0x00CFE641` | `D3DXMatrixMultiply` SSE (native, bit-exact) |
| `0x00820BD7` | sound thread entry |
| `0x005BE800` | HUD |

## Done or in the working tree

| Feature | Toggle | Result |
|---|---|---|
| Render thread, presenter, D3D9 shortcuts, GL state cache | `NFSMW_PRESENT_THREAD`, … | shared with U2 |
| Native math (9 functions), bPool | `NFSMW_NATIVE_MATH`, `NFSMW_NATIVE_SCENE` | |
| Native preshader VM | `NFSMW_PRESHADER` | 294,203 programs verified, 0 mismatches |
| N1 follower items (per-item constants as W×M without D3DX) | `NFSMW_N1`, `NFSMW_N1_STATS`, `NFSMW_N1_PROBE` | emulator: 97% of items fast or early-out |
| Lighting cache | `NFSMW_N1_LIGHT` | ~45 of ~135 lighting commits a frame from the cache |
| Native world walk | `world_walk.c` (`NFSMW_NATIVE_WALK`) | first device run lost 4.6% to vtable resolution (now cached) |
| Small-object and distance cull | `NFSMW_CULL_PIXELS`, `NFSMW_DRAW_DIST`, `NFSMW_CULL_KEEP_PX` (24), `NFSMW_CULL_STATS` | a hard 200 m cut: 557 → 413 draws, skyline lost |
| Hot code block + huge pages | `ports/r36s/hot_text.ld`, `NFSMW_HUGE_TEXT`, `NFSMW_THP` | Clang PGO `.text.hot.*` in one 2 MB-aligned block, remapped to THP when available |
| GCC 11 PGO | build | device gain to measure |
| Sound semaphore posts without the machine | | removed most of the 5–12% sound-mutex wait |
| Half-rate HUD | `NFSMW_HUD_HALF` | |
| VP6 decoder | `vp6_dec.c`, `NFSMW_VP6` | |

## Open (backlog, 2026-10-30)

| # | Item | Effort / gain (0–10) | Expected |
|---|---|---|---|
| N1 | native world draw loop with effect work done natively | 9/9 | −10–15 ms game thread |
| N3 | Clang 17 + PGO for game and d3dx9_26 | 5/6 | −3–5 ms |
| N5 | native constant-state application and dirty marking | 4/3 | −1.5 ms |
| N6 | runtime glue: inline stats, handle-lookup cache, fewer copies | 2/3 | −1–1.5 ms |
| N7 | VAOs and fewer GL calls per draw | 5/5 | −3–5 ms render (needed once game < ~35 ms) |
| N8 | native audio decoders and mixer | 6/3 | −1–3 ms |
| N9 | HUD every other frame | 5/3 | −1.5–2 ms |
| N10 | native vehicle physics core | 7/2 | −1–2 ms |
| T1 | hard draw distance | 0/6 | −150 draws, −6–8 ms game, −5–6 ms render; **skyline goes** |
| T2 | less traffic and fewer police | 3/5 | gameplay change |
| T3 | steady 25 fps cap | 0/4 | **use 20 or 30 on a 60 Hz panel** (playbooks/vblank-pacing.md) |

Estimate from the backlog: a steady 30 fps needs N1 plus most of N2–N7 without trade-offs; with T1/T2, N2–N6 may be enough.

## Cross-game tools

- `scripts/match_funcs.py REF_GEN TARGET_GEN out.json 0x...`: aligns lifted functions by their normalised instruction streams (difflib ratio; 1.0 = identical).
- `scripts/map_consts.py REF_GEN TARGET_GEN 0xREF:0xTGT --diff`: maps globals and constants between the games.
- MW's `src/runtime/world_cull.c` is **U2's source kept as reference**. It isn't built for MW.

## Packaging (PortMaster)
- Dev package `ports/r36s/package/` (NFSMW.sh, nfsmw.cfg, nfsmw.gptk, port.json, README.md, widescreen/). The **binary is 110 MB**: split it for a PortMaster-New PR (tools/build_data.py).
- The launcher has `pm_finish` and `pm_platform_helper`, but no `$GPTOKEYB`, a trap, system tweaks (governors, swapfile, drop_caches, THP), 287 lines; no screenshot, gameinfo.xml or licenses (playbooks/portmaster-conformance.md).

