# Port an optimisation from one game to another

**Use when:** something works in one port (e.g. NFSU2) and the user wants it in another (e.g. NFSMW,
or Burnout 3).

## Steps
1. **Classify what's being ported:**
   - **Runtime code we own** (presenter, GL state cache, texture cache, launcher, build). It usually ports directly; diff and merge. The NFS ports share sources.
   - **Game-specific native code** (a walk, a flush, effect handling). It ports only if the target game has the same code.
2. **Check the target has the same code:**
   - Same toolchain (NFS U2 → MW): `scripts/match_funcs.py REF_GEN TARGET_GEN out.json 0x<ref>` in the MW repo.
     - Similarity ~1.0: identical; port the addresses with `scripts/map_consts.py`.
     - 0.8–0.95: same source, different compile; re-prove floating point.
     - Under ~0.8: different code; it's new work.
   - Different toolchain (pcrecomp → xboxrecomp): only the *idea* ports. Re-locate the equivalent with a profile.
3. **Check the target's limiting path first.** An optimisation that paid in one game can be off the limiting path in the other:
   - U2's group replay targets D3DX state that MW handles in a different module;
   - Burnout's bottleneck was texture thrash and submission waits.
4. **Re-run the whole verification** in the target (workflows/implement-native.md, step 6). A verify mode from the source game doesn't carry over.
5. **Record** the mapping (source address → target address, similarity) in the target's backlog, as the MW backlog does.

## Known mappings
See ports/nfsmw.md "Cross-game tools" and the MW backlog's "Open (leads)" table:
- `sub_005E9730` → `sub_00731B10` is identical;
- most scene code is 0.19–0.62 (different).
