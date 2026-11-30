# Patterns for changing recompiled or decompiled game code safely

Recompiled code (pcrecomp, xboxrecomp…) keeps the original CPU's semantics: guest registers, x87
precision, flags, guest memory and stack, and calling conventions. That bookkeeping is the cost. Removing
it in hot spots is the gain. The patterns below are what the user's ports use; follow them in any port.

## Native replacement of a guest function

1. **Choose by inclusive wall time on the limiting thread**, not by self time. A flat profile (the largest function under ~3–5%) means no single rewrite pays: look for a *subtree* to own (a walk, a submit path, a decoder) or for build-level gains (core/build-and-layout.md).
2. **Replace through the toolchain's mechanism:**
   - **pcrecomp (NFS ports):**
     - the build renames the lifted `sub_X` to `sub_X_orig` (a wrap list in the build script), so every caller reaches the native one;
     - `config/overrides.txt` replaces whole bodies;
     - `config/hooks.txt` gives the host control at instruction sites.
   - **xboxrecomp (Burnout 3):** `recomp_manual.c` overrides, plus runtime headers patched in by the port (`ports/r36s/runtime/*`, `apply_runtime.py`, `patch_generated.py`).
   - **Decomps:** edit the function, keeping the original as the reference in the test harness.
3. **Same observable behaviour.**
   - The same memory reads and writes, calls in the same order, and the same calling convention when calling back into guest code.
   - The same final register and flag state where callers can observe it.
   - The same floating-point operation order and precision (x87 24/53/64-bit precision control, no FMA contraction: `-ffp-contract=off`).
   - "Looks the same" isn't proof: compilers reorder x87 operations differently between builds and games.
4. **Fall back instead of guessing.** For inputs outside the verified domain (overlapping buffers, unusual coefficients, address wrap, an empty pool, a rarely used shader type), call the original. Burnout's XMV colour converter and U2's draw-list flush both do this.
5. **Differential verification** before it becomes the default:
   - **Verify mode** (`*_<FEATURE>=2`) runs native and original on the same inputs, compares all written memory and registers (undo log, then rerun), and logs mismatches.
   - **Randomised differential tests** with complete initial memory, all registers, rounding modes and edge values (signed zero, infinities, NaN). Burnout: 4,000 XMV and 20,000 visibility cases on x86-64 and AArch64/QEMU.
   - **Long real runs:** NFS required 0 mismatches over 10⁵–10⁶ calls in a race.
6. **Measure per call** (cycle counter `cntvct_el0` on aarch64), then on the whole frame on the device. A per-call gain that the frame doesn't show is real but small; say so.

## Switches and logs

- **An environment switch per feature, read once:**
  - NFS: `NFSU2_X` / `NFSMW_X` = 0 off, 1 on, 2 verify.
  - Burnout: `RECOMP_R36S_NO_X=1` to disable, `RECOMP_R36S_X_FAST=1` for opt-in.
- **Defaults:** a feature is default-on only after its verification passes. Experimental features stay opt-in and are **not installed on the user's card** until validated.
- **Logs** have a fixed prefix per port and subsystem (`[NFSU2 SCENE]`, `[NFSMW N1]`). Periodic stats every N frames, never per frame on the hot path.
- **Every package records its identity:** build hash, toolkit revision, exe variant, max glibc symbol (Burnout's `BUILDINFO`, NFS's guest key). Device logs print it, so results tie to a binary.

## Things that look like wins and usually aren't

- **Skipping work whose inputs "look unchanged"** when the original keeps hidden shared state (MW's D3DX evaluation skip was wrong 4% of the time).
- **Moving game work to another core** when it shares globals or heap objects with the rest of the frame (MW render split study: not separable without a rewrite).
- **Pinning all guest threads to all cores** (Burnout: no consistent benefit).
- **Snapshot-and-compare caching of large state per object** (MW object replay: −4 fps).

See core/tried-and-failed.md.
