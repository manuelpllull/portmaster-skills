# Adaptive cut distance

## Status
Not started on either port. It depends on far-shell.md (or on accepting visible distance changes).
- **Burnout 3:** static switches `graphics.scenery_detail` and `graphics.vehicle_detail` exist. Adaptive not started.

## Goal
Hold the frame cap on the heaviest stretches by pulling the cut distance in while frames run late, and
pushing it out when there's room.

## Evidence
- **PSP:** `near_adapt` lowers the building detail distance (70–130 m) when a frame runs late. Its telemetry has detail, cap, avg, lo, hi, drops and wait_ms (EBOOT strings).
- **Cost model:** each item removed saves ~33–55 µs of game thread, so a 20 m change near the cut moves milliseconds.

## Preconditions
- A distance cut with a shell, or with a fog that hides the edge (U2), so moving D doesn't open holes in the sky.
- The game-thread frame time is available each frame (the PERF accounting already measures it).

## Steps
1. Keep an EMA of the game thread's wall time per frame (α ≈ 1/30).
2. Above the budget (33.3 ms at 30 fps; 50 ms at 20), lower D one step (10 m) at most every 0.5 s, down to a floor (e.g. 120 m).
3. Below the budget minus a margin (e.g. 4 ms) for 2 s, raise D one step, up to the user's setting.
4. Apply the change at a quiet moment (not during a camera cut), and don't let it oscillate (hysteresis).

## Toggle and logs
- `*_ADAPT_DIST=0|1`, with the floor and ceiling in the cfg file.
- Every 120 frames, log D's average, minimum and maximum and the number of steps down.

## Acceptance
- On the worst route, % of frames on time rises and the p90 frame time falls under the budget (`perf_log.py compare`).
- D stays at its ceiling on light routes.

## Risks and rollback
- Visible pumping of the horizon: use slower steps or a lower ceiling.
- `*_ADAPT_DIST=0` keeps a fixed D.

## Record
Backlog row with the routes, on-time % before and after, and the D range seen.
