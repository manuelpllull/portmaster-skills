# Implement: replace a hot guest function or subsystem with native code

**Use when:** the plan is a native rewrite of lifted or recompiled code (a walk, a submit path, a
decoder, math, a DSP stage).

## Steps
1. Open templates/native-port-checklist.md and keep it updated as you go.
2. **Read the original first:**
   - the lifted C, and the disassembly if needed;
   - list every memory access, call, early exit, and floating-point operation with its precision.
   - For pcrecomp ports, look for an already-native sibling (`src/runtime/*.c`) and reuse its call helpers (`ccall`, `icall`, guest stack pushes).
3. **Hook it** through the port's mechanism (core/recomp-patterns.md, the port profile).
   - Keep the original callable as `*_orig` or the generated reference.
   - Map addresses for every exe variant.
4. **Write the native version:**
   - same order of effects;
   - fallbacks to the original for unverified inputs;
   - no `-ffast-math`, no FMA contraction;
   - NEON only where it keeps bit-exact results.
5. **Add the switch** (0/1/2 verify, or the port's NO_X / X_FAST convention) and a periodic stats line (calls, fallbacks, mismatches).
6. **Verify in this order:**
   1. builds with the feature off: identical behaviour;
   2. randomised differential tests (x86-64 and AArch64/QEMU);
   3. verify mode through a real race in the VM: 0 mismatches;
   4. per-call timing;
   5. device frame measurement (workflows/verify-and-measure.md).
7. **Default it on** only after step 6.3. Leave installation on the user's card to them, unless they asked.

## Don't
- Don't change what the game computes "because it looks equivalent". Prove it.
- Don't skip the verify mode because the code is "simple". The MW evaluation skip looked simple and was wrong 4% of the time.
