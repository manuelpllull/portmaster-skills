# Cost model: estimating a change before building it

Turn an idea into milliseconds on the **limiting path** (core/method.md) before anyone writes code. Unit
costs are per port, in `ports/<port>.md`. The NFS numbers below are worked examples, because they're the
best measured.

## Formulas

- **Removing N units** (items, draws, uploads, passes) from the limiting path:
  saving ≈ N × cost per unit on that path, minus the cost of whatever replaces them.
  - Also count the units removed from other paths: one item removed in NFS saves game-thread time *and* a draw's driver time on the render thread.
- **Making a function faster:** saving ≈ its **inclusive wall share** of the limiting thread × that thread's ms per frame × the fractional speed-up.
  - Use wall-clock stacks (`scripts/profile_report.py wall --focus FUNC`), not self time.
- **Moving work to another core:** saving ≈ the moved ms, *only if* the limiting thread no longer waits for it. Check the wait breakdown after the move.
- **Frame time from thread times:** wall ≈ max(limiting-thread CPU + its waits, other pipelines), then rounded up to whole vblanks when vsync is on (16.7 ms at 60 Hz).
  - A 34 ms frame under a 30 fps cap takes 50 ms. Savings that bring the p90 under 33.3 ms are worth far more than savings that don't cross that line.

## Worked examples (NFS recomps, device, Oct–Nov 2026)

| Unit | U2 | MW |
|---|---|---|
| Game thread per world item (walk, D3DX, draw submission) | ~55 µs | ~33–46 µs |
| D3DX CommitChanges / BeginPass | (cached) | ~24 µs / ~29 µs |
| Mali driver per draw (render thread) | ~22 µs | ~34 µs |

- **MW's hard 200 m cut**, ~150 items: 150 × ~40 µs ≈ 6 ms game, and 150 × 34 µs ≈ 5 ms render. The backlog measured −6–8 / −5–6 ms.
- **A native far shell** of 20–40 draws adds ~1 ms render and almost no game time, because it bypasses D3DX: net ≈ −6 ms game, −4 ms render.
- **MW's world walk** is 54% of a ~40 ms game thread ≈ 21.6 ms. A 30% faster walk ≈ −6.5 ms.

## How much to trust a number

| Source | Trust for timing |
|---|---|
| Device run, same scene, several runs, median | high |
| Device run, one run | medium (±3–5%, temperature) |
| VM or desktop CPU profile of our own code | relative only |
| QEMU user emulation + software GPU | none for timing; use it for draw counts and correctness |
| A backlog's "expected" column | an estimate: say so when quoting it |
