# Experiment: <short name>, <date>

| Field | A (baseline) | B (change) |
|---|---|---|
| Build identity | <hash / BUILDINFO / guest key> | |
| Switches | | |
| Evidence kind | device / VM / QEMU / desktop | |
| Scene | <race, car, camera, cap, options; frames skipped at start> | |
| Runs | <n> | <n> |
| Temperature / clocks | | |

## Results (median over runs, p10–p90)
| Metric | A | B | B − A | Verdict |
|---|---|---|---|---|
| % frames on time | | | | |
| Wall ms/frame (p50, p90) | | | | |
| Limiting-thread CPU ms/frame | | | | |
| Other threads (render, driver, present wait) | | | | |
| Draws/frame | | | | |
| Hitches (count, main cause) | | | | |
| Major faults/frame, swap MB | | | | |

(`scripts/perf_log.py compare A.log B.log --from-frame race` fills most of this for the NFS ports.)

## Correctness
Verify-mode mismatches, differential test counts, screenshot comparison at fixed spots.

## Conclusion
Better / worse / within spread. What it means for the next step. Anything left unmeasured on the device.
