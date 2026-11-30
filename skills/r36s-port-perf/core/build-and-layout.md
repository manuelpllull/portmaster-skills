# Build configuration and code layout for the A35

A recompiled game is tens of MiB of generated C (NFSU2: 78.9 MiB of `.text`, ~9M lines). Its profile is
usually flat. That makes compiler and linker choices a real lever: they speed up all of the code at once,
which no single rewrite can.

| Lever | Status in the user's ports | Notes |
|---|---|---|
| `-O2 -mcpu=cortex-a35` | NFS: yes. Burnout: the toolchain file targets aarch64 | `-O3` grows code: measure the I-cache effect before using it |
| `-ffp-contract=off`, no `-ffast-math` | NFS: yes | Keeps x87-equivalent results. Required for behaviour preservation |
| PGO (GCC or Clang) | NFS: GCC 11 and Clang 17 scripts (`pgo_vm.sh`, `pgo_clang_vm.sh`). Burnout: listed as future work | Train on the scenes that matter (races, not menus). VM-trained profiles reflect VM behaviour; the device is better |
| LTO / ThinLTO | NFS U2 backlog #17 (needs lld, and more than 3 GB for the link) | Flat profiles with many small functions gain from cross-file inlining |
| `-ffunction-sections` + hot-code block | NFS MW: `hot_text.ld` (+ THP remap). U2 and Burnout: not yet | playbooks/hot-code-layout.md. The PSP port shipped PGO + LTO + `hot.ld` in every release |
| Ordering within the hot block by sample weight | none yet | `scripts/hot_layout.py order` |
| Huge pages for code | MW: `hugeText()` when THP exists. dArkOS 4.4 has none | Conditional on the kernel. Grouping helps without it |
| glibc baseline | NFS: compat layer for glibc 2.17+. Burnout: Debian 10, glibc 2.28 | PortMaster images vary. Record the max glibc symbol in the build identity |
| `RECOMP_LOCAL_REGS`, x87 local window (pcrecomp) | NFS: yes | Recompiler-level: guest registers held in host registers |

**Measure build changes** with the same scenes. They change nothing visible, so screenshots plus
0 verify mismatches confirm behaviour.
