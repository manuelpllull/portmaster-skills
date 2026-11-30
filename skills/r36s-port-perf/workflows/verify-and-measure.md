# Verify and measure a change

**Use when:** something is implemented and needs to be judged, or the user brings A/B logs.

## Correctness first
1. **Differential:**
   - verify mode with 0 mismatches over a real race;
   - randomised tests passing on x86-64 and AArch64/QEMU (core/recomp-patterns.md).
2. **Rendering:**
   - screenshots at fixed spots, A vs B;
   - the regression scenes pass;
   - a default-framebuffer probe for anything touching presentation.
3. **Behaviour:** the same race outcome in a scripted run where the port supports one (key scripts, autodrive).

## Then speed, on the device
1. **Same scene, same options, same cap.** ≥ 3 runs per side, at similar temperature. Skip the start (`--from-frame race` for the NFS logs).
2. **Compare:**
   - NFS: `scripts/perf_log.py compare A.log B.log --from-frame race`.
   - Burnout: `perf-report.py` on both CSVs.
   - Both: if profiles exist, `scripts/profile_report.py diff`.
3. **Judge on:**
   - % of frames on time and p90 frame time;
   - limiting-thread ms;
   - hitch count.
   - A delta within the run-to-run spread is "no measurable change", not a win.
4. **If only emulator or desktop data exists:** report it as such, and list exactly what's needed on the device.

## Output
templates/experiment-report.md filled in, plus a clear verdict: **better / worse / within spread / unmeasured on the device**.
