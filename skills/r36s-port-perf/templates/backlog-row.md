# Backlog rows

Match the port's own table format (read its backlog first). Typical shapes:

**NFS ports, "Done" table** (`docs/R36S_OPTIMISATION_BACKLOG.md`):

| # | Optimisation | Version | Measured | Gain / Complexity (estimate) |
|---|---|---|---|---|
| <n> | <what, with the switch that turns it off> | v<NN> | <evidence kind>: <metric A → B, spread, scene>; verify modes <0 errors>; device gain <measured / to confirm> | <g> / <c> |

**NFS ports, "Remaining" table:**

| Rank | # | Optimisation | Thread | Expected saving | Gain (0–10) | Complexity (0–10) | Notes |
|---|---|---|---|---|---|---|---|
| <r> | <n> | <what> | <thread> | <ms or %> | <g> | <c> | <evidence; ⚠️ trade-off needs the user's approval> |

**Burnout 3** (`ports/r36s/OPTIMIZATIONS.md`): a dated section with what changed, its A/B switch, the
validation (differential case counts, rendering regressions, ASan), measured results with their evidence kind,
and an explicit statement of what is **not** claimed (e.g. "no R36S fps result is established").

Rules for every row:
- Never record an emulator or desktop number as a device gain.
- Keep the switch name, so the result can be reproduced or rolled back.
- Keep the user's approval status for trade-offs.
