# The route the PSP port took, and why it's so much faster

The PSP port of NFSU2 is not a recompilation and not an emulator. It **replaces the original engine**
with a small native engine designed around the target hardware. That engine draws and simulates data that
an **offline generator converts from the user's own disc** into formats shaped for that hardware.

That route, not any single technique, is what makes it fast.

## The numbers that frame the decision

| | PSP port (native engine) | NFSU2 R36S recomp (original PC engine) |
|---|---|---|
| CPU | 1× MIPS Allegrex, 333 MHz | 4× Cortex-A35, ~1.3 GHz: several times the PSP per core, and four cores |
| GPU | PSP GE, 16-bit depth, no vertex cache, 2 MB VRAM | Mali-G31 MP2, ES 3.2 |
| RAM for the game | 24 MB (PSP-1000) / ~52 MB | ~550–650 MB usable |
| Result | 30 fps on **95.8–98.7% of frames** on the densest stretch (Outer Ring); 99.4% within two vblanks in a Drift | game thread **45–50 ms per frame** (~20–22 fps), with the GPU 30–40% idle |
| Where the frame goes | the whole game in < 33 ms on one weak core | ~466 draws per frame at ~55 µs of game thread each, plus x86-semantics overhead, plus the D3D9 → GLES translation |

So the recomp spends **roughly an order of magnitude more CPU per frame** for the same game on a much
stronger CPU. (This is an estimate from those figures, not a measured ratio.) The R36S isn't the problem;
running a desktop engine's per-object design, in emulated x86 semantics, on an in-order core is.

## Anatomy of the route

### 1. A generator, run by the player on their own disc
- **Sources:** the US Xbox ISO or the US PS2 disc (SLUS_210.65). Both are validated by hash, and other revisions are refused.
- **81 conversion steps** (`manifests/steps.json`), each with its declared inputs and outputs:
  - **World:** the city, visibility, roads, GPS, lanes, reset zones, 5 closed tracks, breakable objects, geometry bounds, texture order, distant skyline, mipmaps, lights, world animation, sky, panoramas, fog, rain, ambient sound.
  - **Race:** races, racing lines with speeds and forks, career, difficulty, traffic rules, style moments, drift and drag rules, replay cameras.
  - **Cars:** stock packs, performance packages, physics, original physics data, garage, rims, paints, vinyls, part names, visual rating, traffic, 13 opponent presets.
  - **Presentation:** HUD and screens (FEng packages converted), event markers, menu scene, intro, ending and shop scenes, magazines, controls screen, audio, 28 movies.
- **Output:** each step writes formats the engine consumes **without any per-load derivation** (bounds tables, texture order, mips and tiling all precomputed). Never cut or merge at load.
- **Output identity is verified against a reference** (byte-identical, or "equivalent" where a CPU's float rounding differs).
- **Updates re-run only the steps whose code, options or inputs changed:** a step graph built from a traced generation (`tools/step_graph.py`).
- **Legal model:** nothing derived from the game is distributed. Every converted file comes from the player's own disc on their computer. (The recomps already follow the same principle for game data.)

### 2. A native engine shaped for the hardware (`psp-viewer`, source not in this repo)
- **World:**
  - 64 m cells with independent near, far and collision blobs, streamed in rings;
  - batches merged per texture per cell, so there's **no per-object CPU work at all**;
  - the original PVS and preculler rows reused as data;
  - far shells and vistas;
  - adaptive near detail.
- **Collision:** a 1 m height grid with layers and wall masks, derived from the game's own collision polygons, not from the drawn geometry.
- **Physics:**
  - car records from GLOBALB, through OpenUG2's PhysVehicle model;
  - plus an original-derived "Core" for Drift;
  - plus directed parity fixes (downforce, performance packages, wall glances).
- **AI:** racing lines precomputed offline (elastic band, then a minimum-curvature QP), and the original racer rules for signposts and difficulty catch-up, read from the original executables.
- **Everything else re-implemented to the original's rules:** career, shops, garage composition at runtime, HUD, audio (engine sweeps, AEMS banks, reverb zones), movies, replays, NIS scenes.
- **Memory profiles chosen at boot, PGO + LTO + `hot.ld`, extensive telemetry.**

### 3. How it stays faithful without the original code
- **Rules come from reading the original:**
  - the GameCube `Speed.elf` symbols (class and function names);
  - Xbox and PS2 executables, for tables;
  - PS2 RAM observation, to check values "to six places".
  - The rules are restated in the converter docs, and nothing is copied.
- **Behaviour is checked against the console:** turn rates, acceleration runs (e.g. 70 → 166 km/h in 6.6 s vs 176 on the PS2), and wall slides "within a few mph".
- **Testers report divergences as issues** (#1–#126 so far), each fixed against the original's rule.

## What the route costs

- **Fidelity is earned, not inherited.** `KNOWN_ISSUES.md` (v0.2.4–0.2.6) lists:
  - handling at ~88% of the PS2's turn rate in a measured case;
  - horizontal collisions as a 2D adaptation;
  - custom dyno presets on an older handling path;
  - incomplete career and save coverage;
  - menus, materials, doors and camera details still open.
- A recomp gets all of that right for free, because it *is* the original code.
- **Effort:** a generator of ~29,000 lines of Python across 97 tools, plus a full engine, plus months of parity work (CHANGELOG 0.1.0 → 0.2.6).
- **Per game:** the converters understand NFSU2's formats. MW and Burnout 3 would need their own.

## What it means for the R36S ports

The route can be taken **partially**. The R36S's CPU, four cores and memory leave far more room than
the PSP had, so the hybrid doesn't need the PSP's extremes:

- **Hybrid** (keep the recomp for simulation, rules and UI; replace the static world's drawing with a PSP-style native renderer fed by a generator): removes the per-object path that dominates the recomp's frame, and keeps the original game logic. → playbooks/native-world-renderer.md
- **Retarget the native engine** (the PSP engine on Linux/GLES): NFSU2 only, needs the `psp-viewer` source, inherits its fidelity gaps. → playbooks/retarget-native-engine.md
- **Stay engine-preserving** and keep optimising the recomp: the backlogs' own estimate for MW is that a steady 30 fps needs N1 plus most of N2–N7.

core/routes.md is the decision framework.
