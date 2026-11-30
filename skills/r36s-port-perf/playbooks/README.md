# Playbooks

One file per technique, generic to R36S ports. Most come from the PSP port's measured work, and the
worked examples come from the user's ports. Every playbook has the same sections, so plans and reviews
can rely on them (`tools/validate_skill.py` checks this):

`## Status` · `## Goal` · `## Evidence` · `## Preconditions` · `## Steps` · `## Toggle and logs` ·
`## Acceptance` · `## Risks and rollback` · `## Record`

| Playbook | When it pays | Effort | Trade-off? | NFSU2 | NFSMW | Burnout 3 Xbox | Burnout 3 PS2 |
|---|---|---|---|---|---|---|---|
| [portmaster-conformance.md](portmaster-conformance.md) | the port should install and run as a regular PortMaster port, or be submitted | low–medium | which perf tweaks stay is the user's call | 255-line launcher, no gptokeyb or pm_finish, raw sudo, CRLF .gptk, no metadata | 287 lines, 110 MB binary, no metadata | 264 lines, no gptokeyb or pm_finish, no metadata |
| [native-world-renderer.md](native-world-renderer.md) | the static world's per-object path dominates the limiting thread (route B) | very high (converter + renderer + integration) | look matched by hand; route decision | not started; PSP converters already read NFSU2 | not started | not started | n/a until GLES GS |
| [retarget-native-engine.md](retarget-native-engine.md) | a native engine exists for the game (route C′) | high, if the source exists | it's the native engine's fidelity, not the original's | possible with the `psp-viewer` source | n/a | n/a | n/a |
| [far-shell.md](far-shell.md) | per-object cost on the limiting path, and far objects are many | high | visual | `DRAW_DIST` counts only | T1 measured, rejected without a shell | data has low-detail streams; later | n/a |
| [adaptive-distance.md](adaptive-distance.md) | frames run late in a few heavy areas | low (after a cut exists) | visual | — | — | static detail switches | n/a (quality rule) |
| [hot-code-layout.md](hot-code-layout.md) | large generated code, flat profile | low (build only) | none | **not started** | block done; order not done | not started | not started |
| [vblank-pacing.md](vblank-pacing.md) | fps between two vblank divisors | low | none | check | T3 proposes 25: use 20/30 | check | race at 30; log panel rate |
| [memory-and-swap.md](memory-and-swap.md) | major faults or swap during play | low–medium | top-mip drop is visual | measure | measure | measure | fault_watch in race profile |
| [reflection-rate.md](reflection-rate.md) | dynamic reflections on the limiting path | low | visual | backlog #13 | backlog item 8 | untested | n/a (quality) |
| [io-readahead.md](io-readahead.md) | file waits in hitches | low | system setting | measure | measure | measure | measure |

Pick by expected milliseconds on the **limiting path** (core/method.md, core/cost-model.md). Present the
trade-off playbooks to the user as choices (workflows/tradeoff.md). A port's profile (`ports/`) holds its
current status; update both when something lands.
