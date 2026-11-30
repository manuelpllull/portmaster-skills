# Implement: runtime, graphics layer, launcher or build changes

**Use when:** the change is in code we own around the game:
- the graphics translation layer;
- the presenter or pacing;
- texture or buffer caches;
- the file shim;
- the launcher script;
- build flags and linker scripts.

## Steps
1. **Follow the playbook** if one exists (hot-code-layout, vblank-pacing, memory-and-swap, io-readahead, far-shell).
2. **Graphics layer changes** (core/graphics-translation.md):
   - add a rendering regression scene for the case (the ports have container or Mesa GLES tests);
   - include edge cases: index boundaries, partial clears, mip chains, render-target aliasing;
   - probe the **default framebuffer** before swap, not only render targets.
3. **Launcher and system settings** (governor, swap, THP, read-ahead, timers):
   - optional through the port's cfg;
   - the old value saved and restored on exit (and on a crash, through a trap);
   - both values logged;
   - **ask the user before adding a new one.**
4. **Build changes:**
   - keep a flag to build without them;
   - record them in the build identity (BUILDINFO / guest key);
   - check the glibc baseline does not move.
5. **Add counters to the periodic log**, so the effect shows in the device log without a profiler.
6. Verify and measure (workflows/verify-and-measure.md).
