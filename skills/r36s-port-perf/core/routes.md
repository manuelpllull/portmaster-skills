# Routes: which kind of port should this be?

Before optimising a port item by item, check that the **route** can reach the target at all. The PSP port
(psp/route.md) shows that the route decides performance more than any optimisation inside it.

## The four routes

| Route | What runs | Fidelity | Speed ceiling on the R36S | Effort | Examples |
|---|---|---|---|---|---|
| **A. Engine-preserving, optimised** | the original code (recompiled), with native rewrites of hot spots | inherited (the original) | bounded by the original's per-object design + translation overhead | incremental, each step verifiable | NFSU2/NFSMW recomps, Burnout 3 Takedawn |
| **B. Hybrid: original logic, native renderer for the static world** | recomp for simulation, rules, UI, cars and dynamic objects; a native renderer drawing generator-baked world cells | logic inherited; the static world's look matched by hand | removes the dominant per-object world path (NFS: most of the 450–600 items per frame) | large: a world converter plus a renderer plus integration, but bounded | none yet; the far shell is stage 1 |
| **C. Native engine fed by a generator** | a native re-implementation with converted data | earned through parity work, with gaps | highest: the PSP runs NFSU2 at 30 fps on a 333 MHz core | very large, per game | NFSU2 PSP port |
| **C′. Retarget an existing native engine** | route C's engine ported to a new platform | as route C | very high on the R36S | moderate if the source exists | the PSP engine → R36S (NFSU2 only) |

## When to reconsider the route (plateau signals)

Raise the route question with the user when **any** of these holds:
- The port's own estimate says the target needs most of the open backlog. MW's backlog: "a steady 30 fps needs N1 plus most of N2–N7".
- The limiting path is a per-object or per-draw design cost (units × cost) that no single item removes. NFS: ~466–600 world items at 33–55 µs.
- Recent optimisations deliver 1–5% each against a gap of 30–50%.
- The profile is flat, and code layout and PGO are already done.

The route is the user's decision: it trades fidelity guarantees and effort for speed. Present it with
workflows/route-decision.md. Don't steer a port into route C on your own.

## How to compare routes concretely

1. **Ceiling of route A:**
   - sum the open backlog's expected savings (they're estimates, so say so) against the gap to 33.3 ms on the limiting path;
   - note how many items each need verify-mode work.
2. **Ceiling of route B:**
   - the world path's measured share (NFS U2: the flush path; MW: the walk at 43–54% of the game thread), minus the native renderer's cost;
   - the renderer's cost is ~20–60 merged draws per frame at ~30 µs of driver time each, and near-zero game-thread work;
   - plus the streaming and memory budget (the PSP's city archive is ~530 MB on disk and streamed: on the R36S it must be streamed too).
3. **Route C / C′:** evidence from the PSP: 30 fps on 95.8–98.7% of frames on one 333 MHz core. On the R36S the question becomes fidelity and effort, not speed.
4. **The fidelity risk for each route:** what has to be matched by hand (B: the world's look; C: everything) vs what's inherited.

## Hybrid (route B) design constraints

- **Keep the recomp authoritative** for simulation, collision, AI, game state and UI. The native renderer only *draws*.
- **Read the camera**, view and projection, time of day, fog and tint, and the weather from the game each frame. U2 already reads view matrices in `world_cull.c`.
- **Suppress only the static world's draws** in the game's walk or flush. Keep the dynamic objects, cars, particles, shadows, HUD and reflections on the game path.
- **Share the depth buffer:** native world first, then the game's draws, in one frame.
- **Stream the native cells on a spare core**, independently of the game's own section streaming (which keeps running for collision and logic).
- **The generator runs on the PC** (like the PSP's: minutes to hours), from the user's own files. Its output is verified like the PSP's.
