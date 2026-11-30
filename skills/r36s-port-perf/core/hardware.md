# R36S hardware and system facts

| Item | Fact | Why it matters |
|---|---|---|
| SoC | Rockchip RK3326 | |
| CPU | 4× Cortex-A35, ~1.3 GHz under load (1.5 GHz peak), **in-order**, dual-issue | No reordering around cache misses or load-use stalls. Code layout and data locality matter more than on any x86 or A7x. |
| CPU caches and TLB | L1 I/D 32 KB each, a shared L2; the main TLB maps ~2 MB with 4 KiB pages | Recompiled games produce tens of MiB of code (NFSU2: 79 MiB `.text`) with flat profiles: I-cache and iTLB pressure (core/build-and-layout.md). |
| GPU | Mali-G31 MP2 (Bifrost, tile-based) | Driver CPU cost per draw is high (~22–34 µs measured in the NFS ports). Fill rate is modest. Check whether it's the limit before optimising for it: it wasn't on the NFS recomps (GPU 30–40% busy). |
| GL / Vulkan | ES 3.2 on the Mali blob (instancing, VAOs, ETC2/EAC mandatory); Panfrost (Mesa) on ROCKNIX, also with Vulkan through panvk on recent images | No S3TC/DXT: console and PC textures need CPU decoding (core/graphics-translation.md). KMSDRM, no X11. |
| RAM | 1 GB shared CPU/GPU; **~550–650 MB usable** after CMA (128–256 MB) and the OS | OOM kills are instant. The launchers add an SD swapfile, with its own cost (playbooks/memory-and-swap.md). |
| Storage | microSD | Random-read latency dominates. The PSP measured ~3.5 ms per command on its card, whatever the size. |
| Display | 640×480, 4:3, ~60 Hz | The original 4:3 HUD and movies map 1:1. Frame caps should divide 60 (30 or 20). |
| Thermals | CPU reaches 80–82 °C in races | Compare runs at similar temperature. Heat is a reason to move work off cores, even without an fps gain. |
| Kernels | dArkOS 4.4: **no THP, no hugetlbfs**. Newer images may have THP (MW's launcher sets madvise when present) | Huge-page tricks are conditional. Grouping hot code helps either way. |
| Distros | PortMaster lists the R36S for AmberELEC, ArkOS and ROCKNIX; its testing checklist adds dArkOS, muOS and Knulli | PortMaster launchers must be CFW-agnostic (core/portmaster.md). Restore every system setting you change (governors, THP, swap). |
