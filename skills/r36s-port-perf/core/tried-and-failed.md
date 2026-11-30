# Tried and dropped: don't propose these again without new evidence

The lessons generalise beyond each port. Before proposing an idea for any port, check whether a sibling port already paid for it.

Each entry records what was tried, what happened, and what would have to change for it to be worth retrying.

| Port | Idea | What happened | What a retry would need |
|---|---|---|---|
| MW | **Object replay** (`NFSMW_OBJECT_REPLAY`): whole-state snapshots of the render queue's shadow, per object | **−4 fps on the device** (18.3 / 15.1 / 13.5 fps at 440 / 580 / 730 draws). A 9 KB snapshot and compare per object (~600 a frame) while only ~14% replayed; a 2048-slot direct-mapped table lost records; texture swaps inside an unchanged texture set flashed | Records on a fraction of frames only, per-object state limited to the registers and stages the shaders use, an associative table, actual D3D textures among the inputs |
| MW | Replaying D3DX constant states (`0x00C07A8B`) when inputs are unchanged | Never applies: CommitChanges calls it only for changed inputs | — |
| MW | Re-sending unchanged constant states natively in `0x00C06D2D` | Never applies: at BeginPass every constant state has newer inputs | — |
| MW | Skipping a state evaluation whose inputs hold their last values | **Wrong in 4% of cases** (1,243 of 30,488 in verify): the input gather shares a register file across the pass | A native state engine that owns the register file |
| MW | Group-level replay of the world walk | Worth ~0.4 ms: only ~14 material-group setups a frame | — (per-object replay is where the time is) |
| MW | Moving the world walk or the render pass to another core | The walk writes 20 globals the rest of the pass reads; simulation N+1 moves heap objects the render pass reads | Per-thread copies of those globals, or a full snapshot: a rewrite of the game's frame |
| MW | Moving the render queue's filtering to a pipeline thread | ~0.6 ms possible, with ordering risk: N1 and the lighting cache read the shadow synchronously | — |
| MW | Small-object culling only (under 3 px) | 2 of ~354 boxes per frame: the far objects are big on screen | — (see playbooks/far-shell.md) |
| MW | Hard 200 m draw distance alone | −26% draws but **the skyline disappears**: MW shaders ignore the GLES fog | A far shell, or the 24 px keep floor (partial saving) |
| U2 | Huge pages | dArkOS 4.4 has neither THP nor hugetlbfs | A newer kernel. Hot-code grouping helps anyway |
| U2 | A guest-sync redesign | ~0.2 ms per frame: not worth the risk | — |
| U2 | Less traffic | **Rejected by the user** | Don't propose it as a default; only as an explicit option if asked |
| Both | Judging a speed change in QEMU/llvmpipe | Time shares don't match the A35 (D3DX 25% on the device vs ~5% emulated) | Device runs |
| Burnout 3 | Guest thread affinity on all cores | No consistent desktop benefit; not enabled | Device evidence of a scheduling bottleneck |
| Burnout 3 | Conservative draw batching (adjacent draws differing only in geometry packets) | Merged under 1% of submissions in the sampled race: correct but not a draw-count win for this title | Merging across state changes, which needs proof the order is preserved |
| Burnout 3 | Native APU physical-address fast path | 136.7 → 72.4 ms in the microbenchmark; no whole-game gain (55.1 vs 58.6 menu advances/s); opt-in only | Evidence that audio translation is on the limiting path |
| Burnout 3 | Validating the display from render-target captures | Missed a presenter bug that showed only the centre of the image on the device | Probe the default framebuffer before swap |
| PSP | Splitting batches per model for finer preculling | +54% batches, no faster frames | — (a lesson about draw-call cost vs culling grain) |
| PSP | Cutting or merging geometry at load time | −4–14 points of on-time frames | Do it offline |
| PSP | H.264 movies on the Media Engine | Froze the PSP-3000 | — (PSP-only) |
