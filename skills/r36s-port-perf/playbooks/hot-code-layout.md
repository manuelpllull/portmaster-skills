# Hot-code layout

## Status
- **MW:** done in the working tree. `ports/r36s/hot_text.ld` gathers Clang PGO's `.text.hot.*` into one 2 MB-aligned block (`__nfs_hot_start`..`__nfs_hot_end`), and `main.cpp hugeText()` remaps it onto THP when the launcher could set madvise (`NFSMW_HUGE_TEXT`, `NFSMW_THP`). The functions aren't ordered within the block.
- **U2:** not started. 78.9 MiB of `.text`, with hot code scattered among cold code.
- **Burnout 3:** not started (PGO is listed as future work). xboxrecomp's generated C is compiled in Docker: add `-ffunction-sections` and the INSERT script to the R36S CMake toolchain.
- **Any recompiled port:** large generated `.text` plus a flat profile is the case where this pays.

## Goal
Make the code the game thread runs contiguous, so fewer I-cache lines and TLB pages are needed per
frame, on a CPU that can't hide misses (the A35 is in-order).

## Evidence
- **U2:** a flat profile (the largest function is 0.6–3%); `.text` is 78.9 MiB; the dArkOS 4.4 kernel has no huge pages.
- The A35's main TLB maps ~2 MB with 4 KiB pages (core/hardware.md).
- **PSP:** every release ships PGO + LTO + `hot.ld` (psp/frame-control-and-build.md).

## Preconditions
- A Clang PGO `use` build of the lifted code (`pgo_clang_vm.sh`) with **`-ffunction-sections`**.
- A device race profile (`*_PROFILE=race:300`) and the build's `.debug` file.

## Steps
1. **Baseline:** run `scripts/hot_layout.py report <binary.debug> prof_samples.txt` on the current build. Note the pages and 2 MiB regions covering 90/99% of samples, and the hot-block share if there is one.
2. **U2:**
   - Add `-ffunction-sections` to the guest flags.
   - Copy MW's `hot_text.ld` and link with `-Wl,-T,hot_text.ld` (an `INSERT` script keeps the default one).
   - Port `hugeText()` and its launcher THP block with `NFSU2_HUGE_TEXT` / `NFSU2_THP`. It's harmless where THP is missing.
3. **Check the section names** the compiler emitted: `objdump -h <lifted object> | grep -E 'text\.(hot|unlikely)'`. Clang marks hot functions only with profile data; GCC uses `.text.hot.` / `.text.unlikely.` with `-freorder-functions`.
4. **Both, order within the block (the PSP's extra step):**
   - Run `scripts/hot_layout.py order <binary.debug> prof_samples.txt --out hot_order`.
   - lld: `-Wl,--symbol-ordering-file=hot_order.txt`.
   - GNU ld: merge `hot_order.ld`'s ordered patterns into `hot_text.ld`'s block, before the generic `*(.text.hot .text.hot.*)`.
5. **Re-profile on the device** and run `report` again.

## Toggle and logs
- Build-time change. Keep a build flag (`HOT_TEXT=0|1`) for A/B.
- At runtime, `*_HUGE_TEXT=0` turns the remap off. MW logs `transparent huge pages: …; hot code N KB`.

## Acceptance
- `report`: the 4 KiB pages covering 90% of samples fall sharply (they should fit inside the block), and the hot-block share is > 90%.
- Device: game-thread CPU ms per frame falls beyond the run-to-run spread (`perf_log.py compare`, ≥ 3 runs each).
- Optionally, `perf stat -e iTLB-load-misses,L1-icache-load-misses` if the kernel exposes them.
- Identical screenshots and 0 verify mismatches: code placement mustn't change behaviour.

## Risks and rollback
- A profile trained in the VM may mark different functions hot than the device runs. Use a device profile for `order`.
- Link-time memory on a 3 GB VM. Linker script typos fail loudly at link time.
- **Rollback:** link without the script.

## Record
Backlog row: report numbers before and after, game-thread ms on the device, kernel THP state.
