# Pacing at whole vblanks

## Status
- **U2:** caps of 30 and 60 (`--cap30`, `--cap60`).
- **MW:** default 30. Backlog T3 proposes a steady 25 fps cap.
- **Burnout 3:** `RECOMP_PRESENT_PACING=sleep`, spin tail off, vsync from `takedawn.cfg`. Check the cap divides the panel rate.

## Goal
Even frame delivery. With vsync on a ~60 Hz panel, every frame lasts a whole number of vblanks.

## Evidence
- The presenter thread waits in `SwapWindow`, so presentation snaps to vblanks.
- 25 fps doesn't divide 60, so frames alternate between 2 and 3 vblanks (33 and 50 ms): judder at an average that looks fine.
- **PSP:** pacing is counted in vblanks per frame, and the quality metric is % of frames on time (Outer Ring 95.8% vs 97.8%).

## Preconditions
The panel's refresh rate is known: log the DRM mode or `SDL_GetCurrentDisplayMode` at boot.

## Steps
1. Log the refresh rate at boot.
2. Offer caps that divide it: 30 (2 vblanks) and 20 (3 vblanks) at 60 Hz. Make 20 the steady fallback instead of 25.
3. From the presenter's timestamps, count the vblanks each frame was on screen. Print a histogram (1/2/3/4+) and the % on time for the cap, with the PERF line every 120 frames.
4. Let the FramePacer drop missed deadlines rather than accumulate lateness (it already does).

## Toggle and logs
- `--cap20` / cfg `cap=20`.
- `[… PACE] refresh 60.0 Hz; vblanks 1:a 2:b 3:c 4+:d; on time X%`.

## Acceptance
On a route that runs between 20 and 30 fps:
- the 20 cap shows ≥ 95% of frames at exactly 3 vblanks;
- the user, asked to compare 25 and 20 side by side, prefers or accepts 20.

## Risks and rollback
- 20 fps feels slower even when it's smoother. That's the user's call: present both.
- Rollback: the previous cap.

## Record
Backlog: replace T3's 25 with the chosen cap and its on-time %.
