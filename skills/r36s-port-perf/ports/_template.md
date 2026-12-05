# <Game>: `<repo folder>`

Snapshot <date>. Current state lives in <the port's backlog or optimisation notes path>.

## Route
A / B / C / C′ (core/routes.md), and any decision the user recorded.

## Stack
- Port type: engine-preserving (static recompilation / wrapper) or engine-owning (decomp / source port / native)
- Toolchain: <recompiler or decomp project and pinned revision>; original binary and build identity check
- Graphics: <source API> → <GLES 2 / GLES 3 / Vulkan> layer, where it lives
- Audio: <software mixer / emulated APU / native>
- Build: <docker / cross toolchain>, flags, PGO/LTO state, glibc baseline
- Package: PortMaster launcher <path>, which system settings it changes (governor, swap, THP, timers)

## Where a race frame goes (device)
- Limiting path: <thread>, <ms per frame>; other paths: <ms>
- Draws per frame; GPU busy %
- Unit costs: <per item / per draw / per upload / per pass, µs>
- Evidence kind and date for each number (device / VM / QEMU / desktop)

## Key functions and data
| Address / symbol | What | Native? |
|---|---|---|

## Switches and logs
| Switch | Meaning | Default |
|---|---|---|
- Periodic log lines and their format; the profiler and its output files; how to read them (scripts/)

## Done
| Change | Switch | Evidence |
|---|---|---|

## Open
| Item | Expected saving | Effort | Trade-off? |
|---|---|---|---|

## Tried and dropped
Port-specific rows also go into core/tried-and-failed.md when the lesson generalises.

## Packaging (PortMaster)
Package folder, launcher name and length, port.json state, metadata present (screenshot, gameinfo.xml, licenses), files ≥ 90 MB, `pm_lint.py` result, how it is installed on the device. Official-port verdict and date, if assessed (core/official-port.md).

## Playbook status
| Playbook | Status here |
|---|---|
| native-world-renderer | |
| retarget-native-engine | |
| portmaster-conformance | |
| far-shell | |
| adaptive-distance | |
| hot-code-layout | |
| vblank-pacing | |
| memory-and-swap | |
| reflection-rate | |
| io-readahead | |
