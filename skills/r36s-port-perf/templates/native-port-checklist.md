# Native replacement checklist: <function / subsystem>

- [ ] **Chosen by inclusive wall share** on the limiting thread: <share>, <ms per frame>, evidence <kind>
- [ ] **Behaviour inventory:**
  - memory reads and writes;
  - calls (order, convention, callbacks into guest code);
  - observable registers and flags;
  - floating-point precision and operation order;
  - early exits.
- [ ] **Fallback cases** routed to the original: <list>
- [ ] **Hooked through the port's mechanism** (wrap list / overrides / runtime patch), with the original kept callable as the reference
- [ ] **Exe variants:** addresses through the port's mapping (e.g. `nfs_exe_addr.h`)
- [ ] **Switch:** 0 off, 1 on, 2 verify (or `NO_X` / `X_FAST` per the port's convention), read once
- [ ] **Differential tests:** random inputs with full memory and register state, edge values (±0, inf, NaN, overlap, wrap), on x86-64 and AArch64/QEMU
- [ ] **Verify mode** through a real race: <calls checked>, 0 mismatches
- [ ] **Per-call timing** (cntvct_el0) before and after
- [ ] **Device frame measurement:** templates/experiment-report.md
- [ ] **Backlog row and port profile updated**
