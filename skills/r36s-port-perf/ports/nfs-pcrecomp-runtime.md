# NFS pcrecomp runtime (shared by the NFSU2 and NFSMW ports)

Snapshot 2026-11-05. Most R36S runtime sources are shared, and the MW port merges U2's changes. The prefixes differ:
`NFSU2_` / `NFSMW_` for toggles, `[NFSU2 …]` / `[NFSMW …]` for log lines.

## Contents
1. Lifting and build
2. Threads and the guest machine
3. Native replacements and their toggles
4. The D3D9 → GLES layer
5. Logs and profilers
6. Launcher (PortMaster script)

## 1. Lifting and build

- **pcrecomp** (patched in `patches/pcrecomp/`) lifts the PC exe into `sub_XXXXXXXX` C functions (U2: 27,742 functions, ~8.9M lines), written to `src/recomp/gen/`.
- **One build per exe variant.** U2 supports v1.0 and v1.2 (`config/exe_variants.txt`, `config/exe_functions.txt`), and a binary refuses any other exe. Hand-written code uses **v1.0 addresses**, mapped through `src/runtime/nfs_exe_addr.h`.
- **Compile flags** (lifted code): `-O2 -mcpu=cortex-a35 -fno-pie -DNFS_FIXED_GUEST_BASE=0x1000000000ULL -DRECOMP_TLS=__thread -DRECOMP_TLS_STRUCT -ftls-model=local-exec -fno-math-errno -fno-stack-protector -DNFS_X87_LOCAL -DNFS_X87_LW`, plus `-fwrapv -fno-strict-aliasing -ffp-contract=off`. Never contract floating point: the native code must match the x87 results bit for bit.
- **Recompiler options:**
  - `RECOMP_LOCAL_REGS`: guest registers held in host registers inside a function;
  - x87 local window: the x87 stack as an index, not memory shifts;
  - backward-branch yields;
  - an indirect-call cache.
- **PGO:**
  - GCC: `ports/r36s/pgo_vm.sh`.
  - Clang 17: `ports/r36s/pgo_clang_vm.sh`: `gen` → run with `*_GCOV_DUMP=<frame>` → `merge` → `use`.
  - Training runs happen in an aarch64 VM, so the profile reflects VM behaviour.
- **Docker build:** `build.py` (`--lift-only`, `--native`, `--install`, `--publish`). The first build takes ~30 min on 12 cores.
- **Release:** compiled guest objects are published to a release (`guest-objs-v10/v12.tar.gz`), and CI links them with the runtime. `scripts/guest_key.py` checks they match the commit.

## 2. Threads and the guest machine

| Thread | Role | Notes |
|---|---|---|
| Game (guest main) | simulation, scenery walk, D3DX, D3D9 calls | **the bottleneck** |
| Render | executes the queued D3D9 → GLES commands | ~64–66% of its time is inside the Mali driver |
| Presenter (v37) | swaps buffers, so CPU and GPU overlap | `*_PRESENT_THREAD`, `*_PRESENT_SLOTS=3` |
| Sound (guest) | mixer and streams | U2 `sub_00726117` = MW `sub_00820BD7`; free-running |
| Other guest threads | streaming loader, timers, online | parallel guest threads are enabled |
| DXT decode workers | decode DXT levels off the render thread | `dxt-decode/N` in the thread list |

- The guest machine started as one global lock. The ports moved to thread-local guest CPU state and parallel guest threads, but some runtime calls still need "the machine".
- The WAIT line reports `guest machine` time. A sound thread that posted semaphores while holding the mixer mutex cost MW 5–12% of the game thread until it was fixed.
- **Affinity:** the game and render threads run on cores 1–3; core 0 is left to the OS, audio and input.

## 3. Native replacements and their toggles

The pattern every native rewrite follows:

1. Pick a hot lifted function `sub_X`. Name it by its **v1.0** address and add it to the wrap list (`WRAP_V10` in `ports/r36s/build_guest_vm.sh`).
   - The build renames the lifted definition to `sub_X_orig` in a copy of its source file, so every caller in any file reaches the native version.
   - The function must be defined exactly once in the lifted code.
2. Write the native version in `src/runtime/<area>.c`. It must make **the same reads, writes and calls, in the same order**.
   - Call lifted helpers through the guest stack (cdecl/thiscall/stdcall exactly as the original), using `ccall`/`icall` helpers like the ones in `world_cull.c`.
   - Call COM and D3DX methods through their vtables.
3. Add a toggle read once from the environment: `=0` runs the lifted function, `=1` the native one (default when verified), and `=2` **verify mode**.
   - Verify runs both and compares every written address and register, or the call sequence, logging mismatches as `[NFSU2 TAG] ... bad`.
   - Writes are undone with an undo log before the lifted run.
4. Prove it in the VM: a race in verify mode with **0 mismatches** over hundreds of thousands of calls. Then measure on the device.
5. Floating point: an "identical-looking" function compiled differently can order x87 operations differently. Prove bit-exactness per function, and never assume it from similarity.

Other mechanisms:
- `config/overrides.txt`: guest functions whose body is replaced entirely (lifting failures). It has one column per exe.
- `config/hooks.txt`: instruction sites where the host gets control first (`RECOMP_HOOK`, used for widescreen). One column per exe.
- `NFSU2_NATIVE_RANGE`: hybrid bisection that runs selected ranges natively against the original code.

## 4. The D3D9 → GLES layer (`ports/r36s/d3d9_gles/`)

- MojoShader translates the D3D9 shader bytecode. There's a program binary cache.
- `gl_state_cache.h` filters redundant GL calls. The PERF line reports "GL state calls requested vs reached the driver".
- **Textures:**
  - DXT is decoded on worker threads, because the Mali has no S3TC.
  - Opaque DXT textures become **RGB565**. Alpha ones stay **RGBA8**.
  - Partial D3D mip chains are completed, or sampled without mip filters.
  - CPU shadow copies were removed (they doubled memory).
- Swapchain: **2 buffers**.
- Instancing of replayed groups needs ES 3.x (`*_INSTANCING`). VAOs: `NFSMW_VAO`.
- `*_RENDER_SCALE` renders below 640×480. It helps fill rate only, which isn't the limit.
- **Native draws** can be queued from the game thread straight into the render queue (`nfsD3dDrawInstanced`, `nfsD3dDeviceCall`, `nfsD3dCall`). That's the hook for injecting your own geometry (playbooks/far-shell.md).

## 5. Logs and profilers

Lines printed every 120 frames (parse them with `scripts/perf_log.py`):
- `[… PERF] frame=F game-thread CPU X ms/frame, wall W ms/frame (fps), D draws/frame, G ms/frame of CPU inside the GL driver`
- `[… PERF] process CPU …; threads (ms/frame): …; major faults M/frame, minor …; RSS …, swap S MB, MemAvailable …; textures GL …; cpu0 MHz, temp C`
- `[… PERF] GL state calls … requested, … reached the driver`, `buffer updates …`, `program binary cache …`
- `[… WAIT] game thread: CPU, previous Present, sync calls, guest machine, critical sections, Sleep, events/threads, frame cap, file reads, run queue; render thread: SwapWindow, idle; process reads; sound thread waits`
- `[… PRESENT] render thread waited for a free buffer, presenter waited for the GPU, blit + swap`
- `[… HITCH] frame=F ms (avg), draws; render: compile, link, tex upload, tex create, [buffers], swap; game: [previous frame], sync, machine, cs, sleep, events, file (KB)` (frames over 50 ms and 1.6× the average)
- `[… GPU] load …` (`*_GPU_PROBE`)

Profiler:
- `*_PROFILE=race[:N]` waits until the game has read driving controls for 90 frames with more than 100 draws, then samples N frames (default 200).
- `*_PROFILE=<first>-<last>` samples a fixed frame range.
- Output:
  - `prof_samples.txt` (`pc tid`, CPU time, 1 kHz, every thread);
  - `prof_wall.txt` (wall-clock stacks of the game thread, 48 frames deep; MW needs `NFSMW_PROFILE_WALL=1`);
  - `prof_maps.txt`.
- Read them with `scripts/profile_report.py`.

Per-feature stats include `NFSU2_SCENE_TIMING`, `NFSU2_FX_STATS`, `NFSMW_N1_STATS`, `NFSMW_FX_STATS`, `NFSMW_CULL_STATS`, `NFSMW_DRAW_STATS`, `NFSMW_GLSC_STATS` and `NFSMW_HUD_STATS`. Grep the port for `getenv("NFS` to list them all.

## 6. Launcher (`ports/r36s/package/NFSU2.sh` / `NFSMW.sh`)

- Sets the `performance` governor for CPU and devfreq (GPU, DRAM), and restores the previous governors on exit.
- Runs `sync; echo 3 > /proc/sys/vm/drop_caches`.
- Adds a **512 MB swapfile on the SD card** if swap is under 256 MB, and turns it off on exit.
- MW: sets THP `enabled=madvise`, `defrag=defer` and khugepaged `max_ptes_none=64` when available (`NFSMW_THP=0` skips it), restored on exit.
- Config files: `nfsu2.cfg` / `nfsmw.cfg` next to the binary. CLI: `--cap30`, `--cap60`, `--cap=0`.
- Rule for any new system tweak: make it optional, restore it on exit, and log its old and new values.
