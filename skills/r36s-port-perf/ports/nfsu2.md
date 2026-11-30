# Underground 2: `nfsu2-recompiled-r36s`

Snapshot 2026-11-05 (v37). Check `docs/R36S_OPTIMISATION_BACKLOG.md` and `git log` for anything newer.

## Route
- **Today:** route A (engine-preserving, optimised).
- **Best-placed of the user's ports for route B:** the PSP generator's converters already understand NFSU2's world, and its stage 1 is the far shell.
- **Route C′:** possible if the `psp-viewer` source is available (playbooks/retarget-native-engine.md).
- No route decision recorded yet.

## Where a race frame goes (device)

- Game thread: **45–50 ms CPU per frame**. That's the limit; the budget at 30 fps is 33 ms.
- Render thread: 25–29 ms per frame, of which 16–20 ms is the Mali driver.
- 466 draws per frame (704 before instancing, v34).
- Per world item: **~55 µs of game thread** (effect setup, BeginPass per pass, DrawIndexedPrimitive) and ~22 µs of driver time per draw.
- The profile is **flat**. No simulation function is hot; the hottest self-contained code is scene rendering.

## Key functions (v1.0 addresses)

| Address | What |
|---|---|
| `sub_005CF150` | flushes the render lists: 23 shader slots → material groups → items (native in `world_cull.c`) |
| `sub_005BC940` | material group setup (3.3% self) |
| `sub_005BDAF0` | effect parameters from the world matrix |
| `sub_005D6700` | scenery tree walk for one view (native) |
| `sub_005D62C0` | scenery object setup: visibility bit, flags, box test (1.9% self) |
| `sub_005E9730` | caller of the walk |
| `sub_005C5600` | submit one model: frustum, texture, shader, queue (native) |
| `sub_005CE860` | queue one render item (native) |
| `sub_00440EA0` | bPool allocation (native) |
| `sub_005BC010` | frustum test (native_math) |
| `sub_005B9940` | second render path (7%, open item #3) |
| `sub_00664743`, `sub_00668FAA`, `sub_00663756`, `sub_00660766`, `sub_0066A9F6` | statically linked D3DX effect framework: evaluate state, apply state, … (`fx_cache.c`) |
| `sub_00689A17` | `D3DXMatrixMultiply` (SSE) |
| `sub_005361B0` | HUD (half rate in `hud_half.c`) |
| `sub_00726117` | sound thread entry |

Draw-list globals (from `world_cull.c`):
- shader slots `[0x86EB28 + 4*s]`;
- group lists headed at `0x870D30 + 8*s`;
- item pool `[0x87091C]`, group pool `[0x870918]`;
- current view `[[0x870848]+4]`, view matrices at `0x832DE0 + 0x70*view`.

## Done (with toggles)

| Feature | Toggle | Result |
|---|---|---|
| Effect state memo | `NFSU2_FX_CACHE`, `NFSU2_FX_STATE`, `NFSU2_FX_STATS` | about a third of the game thread was D3DX |
| Native draw-list flush | `NFSU2_NATIVE_FLUSH` | |
| Item runs with learned constant models (W-linear registers) | `NFSU2_FLUSH_MERGE` | |
| Commit runs (stay inside a pass) | `NFSU2_COMMIT_RUN` (2 = verify) | |
| Group replay (L/G/M register classes, verified every 16th use) | `NFSU2_GROUP_CACHE` | |
| Instancing of replayed groups | `NFSU2_INSTANCING` | 704 → 466 draws |
| D3D9 shortcuts from lifted code | `NFSU2_D3D_SHORTCUTS` | −2.7% game path |
| Native scene (pool, queue, submit, walk) | `NFSU2_NATIVE_SCENE` (2 = verify), `NFSU2_SCENE_TIMING` | −15/−17% per call, −3% game thread |
| Native math | `NFSU2_NATIVE_MATH` | |
| Clang 17 + PGO | build | −1.6% (within VM noise); 6–12% on hot subtrees |
| Half-rate HUD | `NFSU2_HUD_HALF`, `NFSU2_HUD_LAZY` | |
| Presenter thread | `NFSU2_PRESENT_THREAD` | expected wall frame toward 27–30 ms |
| Distance cull (counting only by default) | `NFSU2_DRAW_DIST` (0 = count only) | the GLES fog fades to opaque before the distance |

## Open (backlog ranking 2026-10-22)

| Rank | # | Item | Saving | Note |
|---|---|---|---|---|
| 1 | 13 | car reflection map every other frame | 5–10% | needs approval (visual) |
| 2 | 14 | lower physics or AI rate for distant cars | 5–10% | needs approval (gameplay) |
| 3 | 11 | VAOs, batched constant uploads | 10–20% of driver time | |
| 4 | 3 | replay or commit runs for `sub_005B9940` | up to ~5% | |
| 5 | 17 | ThinLTO across lifted files | 0–8% | needs lld and >3 GB for the link |
| 6 | 2 | native world group setup | 2–4% | |
| 7 | 16 | native `sub_005D62C0` | 1–2% | |
| 8 | 15 | fewer particles or no crowds | 2–5% | needs approval |
| … | 4, 6, 9, 12, 7 | CommitChanges in passes, devirtualise hot icalls, flags, NEON mixer, x87 window | ≤ 3% each | |

**Not accepted by the user:** less traffic. **Not available:** huge pages (dArkOS 4.4).

## Skill-suggested additions (not in the backlog yet)

- **Hot-code block:** port MW's `hot_text.ld` (playbooks/hot-code-layout.md).
- **Far shell behind `NFSU2_DRAW_DIST`:** easier than MW, because U2's world is prelit, it's always night, and its shaders take the fog (playbooks/far-shell.md).
- **Pacing:** check the frame cap divides 60 (playbooks/vblank-pacing.md).

## Packaging (PortMaster)
- Dev package `ports/r36s/package/` (NFSU2.sh, nfsu2.cfg, nfsu2.gptk, port.json, README.md, widescreen/). `build.py --install <SD>/ports/nfsu2` copies the program; game data in `ports/nfsu2/gamedata/`.
- Not PortMaster-conformant yet (playbooks/portmaster-conformance.md): no `$GPTOKEYB` or `pm_finish`, raw `sudo`, a trap, system tweaks (governors, swapfile, drop_caches, THP), a 255-line launcher, **CRLF in nfsu2.gptk**, no screenshot, gameinfo.xml or licenses, non-standard port.json keys.
- The binary is ~88 MB (just under PortMaster's 90 MB raw-file limit). The launcher has a `.partNN` update path because the build host could only write ≤ 30 MB files to the card.

