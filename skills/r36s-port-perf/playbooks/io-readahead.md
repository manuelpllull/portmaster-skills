# I/O read-ahead in the file shim

## Status
- Not started.
- The WAIT line reports `file reads` ms per frame and the KB read from storage.
- HITCH lines report `file` ms and KB.
- **Burnout 3:** the kernel HLE maps `D:` to the unpacked disc; not measured.

## Goal
Hide the SD card's latency from the game's streaming reads during races.

## Evidence
- **PSP:** ~3.5 ms per card command whatever the size; reads in 512 KB pieces; neighbouring reads joined; an in-game `io_lat` histogram (psp/baking-io-textures.md).
- **Recomps:** the launcher drops the page cache at boot, so every first read of a track section comes from the card.

## Preconditions
- `perf_log.py` shows `file` as the largest part of race hitches, or non-zero storage KB per frame during driving.
- **Without that, don't do this.**

## Steps
1. Add a latency histogram to the Win32 `ReadFile` shim (`guest_files.inc`):
   - buckets 0.25–256 ms by size class (≤ 4 KB, ≤ 32 KB, ≤ 128 KB, larger);
   - plus the worst read per frame on the game thread;
   - printed with the WAIT line.
2. Identify the stream files and offsets read during driving (`STREAM*.BUN` sections).
3. Prefetch: when the game reads [off, off + len), have a worker call `posix_fadvise(fd, off + len, 4 × len, POSIX_FADV_WILLNEED)`, or `readahead()`. Cap the window by MemAvailable.
4. Alternatively, raise the card's `read_ahead_kb` in the launcher. That's a system setting: optional, restored on exit, and the user asks for it.

## Toggle and logs
- `*_PREFETCH=0|1`, window size in the cfg.
- Histogram lines `[… IO]`.

## Acceptance
On the device: file-dominated hitches fall, and storage reads during driving move off the game thread (the worst read per frame drops).

## Risks and rollback
- Extra memory pressure from the page cache (watch MemAvailable and major faults).
- `*_PREFETCH=0`.

## Record
Backlog row with the histogram before and after.
