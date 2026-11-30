# PSP port lessons: index and verdicts by port type

Source: `pessoal-nfsu2-psp-beta` (v0.2.6, 2026-11-04), a **native** NFSU2 port.
- Converters bake the Xbox/PS2 data into PSP formats, and a small engine (`psp-viewer`) draws them.
- The engine source and `OTIMIZACAO.md` aren't in that repo. The evidence comes from:
  - the converters (`tools/*.py`);
  - `CHANGELOG.md`;
  - `eboot/release.json` and `docs/qualification/*`;
  - telemetry strings in `eboot/EBOOT.PBP`.
- Paths in these files are relative to that repo.
- The lessons are about NFSU2's data and the PSP, but most are about **any streamed open-world or track game on weak hardware**.

**Read route.md first.** The single biggest lesson isn't a technique: the PSP port replaced the original engine with a native one fed by an offline generator, and that route is why it holds 30 fps on a 333 MHz core. The table below lists the techniques *inside* that route, and which survive in other routes.

## Port types (the verdict depends on which one you're in)

- **Engine-preserving:** static recompilations (pcrecomp, xboxrecomp…) and wrappers. The original renderer, walk and visibility code run as they are. Examples: the NFS R36S recomps, Burnout 3 (Takedawn).
- **Engine-owning:** decompilations or source ports where you can change the renderer, and native reimplementations. Data can be re-baked and drawn your own way.

Verdicts:
- **T**: transfers to that type.
- **E**: the original engine already does it (nothing to gain by re-implementing).
- **S**: only for data you convert and draw yourself (e.g. a far shell injected into a recomp).
- **N**: doesn't transfer (PSP hardware quirk).

| Lesson | Engine-preserving | Engine-owning | Playbook | Details |
|---|---|---|---|---|
| Original precomputed visibility (EA's Seeulator lists; Burnout's per-unit 17-entry lists in `streamed.dat`) | E | T: use it, don't re-derive | — | visibility-and-distance.md |
| Preculler bit rows, grouped (9% hidden; a per-model split gave +54% batches and no gain) | E, and a ceiling on re-culling | T | — | visibility-and-distance.md |
| Near detail ends at ~180 m | T (as the cut distance) | T | far-shell | visibility-and-distance.md |
| Far shell 180–650 m from the original LOD sections, vertex clustering (294,708 → 30,896 triangles), baked offline | S | T | far-shell | visibility-and-distance.md |
| Vista panoramas gated by visibility (ungated: 1.2 screens of overdraw) | E / S | T | far-shell | visibility-and-distance.md |
| Model LOD by screen size or distance (NFS cars; Burnout's five switch floats) | E (tunable if the distances are data or constants) | T | — | visibility-and-distance.md |
| Adaptive near detail driven by late frames | T | T | adaptive-distance | frame-control-and-build.md |
| Never derive at load what a converter can store (bounds table: 5.1 of 11.2 s of loader CPU) | T (principle) / S | T | — | baking-io-textures.md |
| Never cut geometry at load (−4–14 points of on-time frames) | S | T | far-shell | baking-io-textures.md |
| Card latency ~3.5 ms per command; read big, in order of use, aligned; pack small files | T (swap, streaming shim) | T | memory-and-swap, io-readahead | baking-io-textures.md |
| Texture caps (city 64, cars 128, shell 32 px at 480×272) | T for memory | T | memory-and-swap | baking-io-textures.md |
| Alpha-coverage-preserving mipmaps | S, or when the translation layer builds mips | T | — | baking-io-textures.md |
| Quantized vertices, batches per texture per cell, decal and sheet clean-up | S | T | — | baking-io-textures.md |
| Static 64 px car reflection cube, unreported by testers | T (data point for a trade-off) | T | reflection-rate | frame-control-and-build.md |
| Vblank-based pacing; % of frames on time as the metric | T | T | vblank-pacing | frame-control-and-build.md |
| Boot-time memory profiles and graceful fallbacks instead of swap | T | T | memory-and-swap | frame-control-and-build.md |
| Incremental rebuilds (garage at 9 fps from full reloads) | T (pattern) | T | — | frame-control-and-build.md |
| PGO + LTO + `hot.ld` hot-function layout | T | T | hot-code-layout | frame-control-and-build.md |
| Fixed benchmark scenes, per-subsystem budget, data ID in logs | T | T | — | frame-control-and-build.md |
| Triangle strips, culling off, near-plane tessellation, CLUT8, 16-bit depth bias, sky first, MJPEG/ME audio | N | N | — | hardware-workarounds.md |
