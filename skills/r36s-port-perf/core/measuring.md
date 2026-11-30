# Measuring on the R36S

## What counts as evidence

| Source | Use it for | Not for |
|---|---|---|
| Device run, fixed scene, ≥ 3 runs, medians and spread | speed claims | — |
| One device run | direction | small deltas (±3–5% noise, temperature drift) |
| aarch64 VM or QEMU with a software GPU (llvmpipe) | correctness, verify modes, draw counts, relative CPU shares of *our* code | timing: ~1 fps, ~95% software GPU; NFS MW's D3DX was 25% on the device and ~5% emulated |
| Desktop native build with a software or desktop GPU (Burnout's gperftools runs) | finding CPU hot spots in host code | R36S fps |
| Microbenchmarks under QEMU targeting the A35 | per-routine speedups | whole-game gain (Burnout: 3.4–4.9× DXT decode, no frame claim) |

**Always say which kind of evidence a number is.** The user's docs are careful about this, and the skill must be too.

## Rules

- **Fixed scenes.** The same race, car, camera, cap and options. Skip the countdown and initial streaming (NFS's profiler waits 90 frames of driving). Keep the same scenes across versions.
- **Distributions, not averages.**
  - Report % of frames on time (≤ 2 vblanks at 30 fps), p50/p90 frame time, a hitch count and their causes.
  - A whole-session average that includes fast menus misleads: Burnout's 6.70 fps CSV average hid ~1 fps race windows.
- **Split the frame by thread and by wait:** game CPU vs wall, render CPU, driver, present wait, sync waits, file reads, page faults.
- **Temperature and clocks.** The launchers set the `performance` governor. Compare runs at similar temperature, and log cpu MHz and °C.
- **Identity.** Every log prints its build hash, toolkit revision, exe variant and switches. The PSP port's data ID exists because a stale file once looked like a code bug.
- **Report "not measured on the device" explicitly** for anything validated only in an emulator.

## Tools in the user's ports (see each port profile)

- **NFS recomps:**
  - `[… PERF]`, `[… WAIT]`, `[… PRESENT]` and `[… HITCH]` lines (parse with `scripts/perf_log.py`);
  - `*_PROFILE=race:N` → `prof_samples.txt` / `prof_wall.txt` / `prof_maps.txt` (read with `scripts/profile_report.py`, `scripts/hot_layout.py`).
- **Burnout 3:**
  - the PortMaster frametime CSV, summarised by `ports/r36s/perf-report.py` (guest flips);
  - `tests/profile-cpu.sh` (desktop gperftools);
  - `tests/arm-profile-background.sh`;
  - notice-level periodic renderer totals in the launcher log.
- **Any port:**
  - `scripts/fault_watch.sh` on the device (major faults and swap per second);
  - `perf` if the image has it;
  - `/proc/<pid>/task/*/stat` for per-thread CPU.

## Recording

Put each result in the port's backlog or optimisation notes:
- what changed and its switch;
- the evidence kind;
- the scene;
- numbers with spread;
- the build identity.

Keep "pending on the device" items visibly pending. Use templates/experiment-report.md and templates/backlog-row.md.
