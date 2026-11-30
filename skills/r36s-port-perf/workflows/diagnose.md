# Diagnose: from a symptom, log or profile to a located cost

**Use when:** the user brings a log, a profile, a frame-rate complaint ("15 fps in the opening race",
"stutters every few seconds"), or asks why something is slow.

## Steps
1. **Classify the evidence:** device / VM / QEMU / desktop (core/measuring.md). Say what it can and can't show.
2. **Summarise it:**
   - NFS logs: `scripts/perf_log.py summary <log> --from-frame race`.
   - Profiles: `scripts/profile_report.py self <binary.debug> prof_samples.txt --maps prof_maps.txt`, then `wall <binary.debug> prof_wall.txt --focus <function>` on the top inclusive entries.
   - Burnout: `ports/r36s/perf-report.py <frametime CSV>`, plus the launcher log's renderer totals.
   - Other ports: the profile's tools section.
3. **Pick the symptom type:**

   | Symptom | Look at |
   |---|---|
   | Low steady fps | thread CPU vs wall, the limiting path |
   | Periodic hitches | HITCH causes: compile/link, tex upload/create, file, sync, machine, swap |
   | Slow only in some areas | draws per frame, distance and visibility, streaming |
   | Slow after a while | temperature and MHz, memory growth, swap and major faults, cache thrash |
   | Judder at a good average | vblank histogram, cap vs panel rate |

4. **Locate the cost:**
   - the function or subtree, its inclusive share, and the units it processes per frame (items, draws, uploads);
   - turn that into ms and units × cost (core/cost-model.md).
5. **Cross-check against known causes:**
   - port profile "done" items: is a feature switched off in this run?
   - core/tried-and-failed.md;
   - core/graphics-translation.md (texture thrash, readbacks, shader compiles).
6. **State the diagnosis** with its confidence, and the one measurement that would confirm it if it's uncertain.

## Output
- **What's limiting**, with numbers and evidence kind.
- **Where the time goes** (a table).
- **The likely causes**, ranked.
- **The next step:** a measurement, or a playbook or proposal.
