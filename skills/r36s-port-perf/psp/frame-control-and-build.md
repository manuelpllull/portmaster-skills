# PSP: frame-time control, memory policy, build, measurement

## Frame-time control

| Lesson | Source | Verdict |
|---|---|---|
| Options "30 fps, steady: the frame rate the game was made for" and "60 fps when the frame has room, 30 when it does not" | EBOOT strings | T (playbooks/vblank-pacing.md) |
| **Adaptive near detail** (`near_adapt`): the building detail distance drops from its setting when a frame runs late (telemetry: detail, cap, avg, lo, hi, drops, wait_ms) | EBOOT telemetry | T (playbooks/adaptive-distance.md) |
| Pacing counted in **vblanks per frame** (a histogram), with a hitch log | EBOOT telemetry | T |
| Hitch watchdog: a panel after 2 s without progress outside loading; a 40 s stall detector on loading screens | `CHANGELOG.md` 0.2.0, 0.2.4 | T (diagnostics) |
| A static **64 px car reflection cube** from the game's showroom environment (`showroom.n2ev`); no tester has reported it in six releases | `tools/convert_car.py` `save_envmap` | T as a data point (playbooks/reflection-rate.md) |

## Memory policy

| Lesson | Source | Verdict |
|---|---|---|
| A memory profile picked at boot from measured free memory ("extended" ≥ 32 MB, "compact" for PSP-1000), with a world-cache target, transition reserve and sleep reserve | `CHANGELOG.md` 0.2.0, EBOOT `memory_profile` | T: the alternative to SD swap |
| Graceful fallbacks with a notice: the shop says when it can't show a part; Drift uses the previous handling and says so | `CHANGELOG.md` 0.2.0–0.2.6 | T |
| **Incremental rebuild:** garage browsing dropped to **9 fps** because each step rebuilt the whole car from the card. Fix: keep the loaded car, read only the new part, update after the D-pad is released | `CHANGELOG.md` 0.2.6 (#114) | T as a pattern: look for full reloads in shop or garage paths that hitch |

## Build

- Every release uses **PGO (63 profiles) + LTO + a hot-function linker script (`hot.ld`)**. Profiles are retrained rarely and reused across releases (`eboot/release.json`, `docs/qualification/RC13-NOTES.md`, `RC14-NOTES.md`).
- **Verdict T.**
  - MW already has the equivalent block (`hot_text.ld`). U2 doesn't.
  - The PSP's extra step is **ordering within the block by sample weight** (`scripts/hot_layout.py order`).

## Measurement

| Lesson | Numbers | Source | Verdict |
|---|---|---|---|
| Fixed benchmark routes: a short sprint (4101), the densest ring (Outer Ring), the worst area (University Hill). Each boot of a benchmark package runs the next route and writes `frame-log.bin` and `viewer-stats.json` | | `tools/ms_package.py` | T |
| **The metric is % of frames on time**, not average fps | Outer Ring: 95.8% (0.2.6) vs 97.8% (0.2.5); compact profile 98.7%; Drift: 99.42% within two vblanks over 1200 frames | `eboot/release.json`, RC13 receipt | T |
| A per-subsystem frame budget, with the CPU vs GPU-wait split | player, traffic, camera_stream, draw_build, hud, race_ai, race_physics, audio_mix | EBOOT telemetry | T (the recomps have PERF and WAIT lines; add per-subsystem only where needed) |
| Streaming telemetry: resident bytes, failed loads by reason, pop-in "holes", load µs/KB by kind | | EBOOT telemetry | T if you stream your own shell |
| A pinned emulator version for regression timing (PPSSPPHeadless 1.20.4; master charges a guessed GE cost); every claim rechecked on hardware | | `tools/ppsspp_run.py` | T as a warning: QEMU/llvmpipe timing doesn't predict the A35 |
| A data ID on screen and in logs (a hash of the converted files); a stale file once looked like a code bug | | `tools/data_id.py` | T: print the build key, exe variant and toggles at boot |
