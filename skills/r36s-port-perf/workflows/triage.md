# Triage: "what should I do next for speed?"

**Use when:** the user asks for the next optimisation, a priority order, or whether an idea is worth doing.

## Steps
1. **Load state.**
   - Read the port profile (ports/) and the port's current backlog or optimisation notes.
   - For NFS ports, run `scripts/backlog.py <repo> --open`.
   - Note the latest **device** numbers and their date.
2. **Confirm the limiting path** (core/method.md).
   - If the newest device evidence is older than the last few landed changes, or is emulator-only, say so.
   - Make "get a device profile" the first step if nothing reliable exists.
3. **Collect candidates** from:
   - the port's open list;
   - the playbooks whose "when it pays" matches (playbooks/README.md);
   - sibling ports' done items that aren't done here (ports/README.md);
   - psp/index.md verdicts for this port type.
4. **Check for a plateau** (core/routes.md, "When to reconsider the route"). If one holds, rank the route options (workflows/route-decision.md) next to the items, with their ceilings. A list of 1–5% items against a 30–50% gap should say so plainly.
5. **Drop candidates** listed in core/tried-and-failed.md, unless the user brings new evidence. Name the entry when you do.
6. **Score each candidate:**
   - expected ms on the limiting path (core/cost-model.md);
   - effort (0–10);
   - risk to behaviour;
   - trade-off yes or no;
   - whether it crosses a vblank boundary.
   - Write the score as a table.
7. **Recommend one next step**, with the cheapest validation that would confirm or kill it. Put trade-off items in a separate "needs your decision" list (workflows/tradeoff.md). Never rank them as defaults.

## Output
- A ranked table: item, expected saving (with source), effort, risk, trade-off, evidence kind.
- One recommendation and its first concrete step.
- Then offer templates/proposal.md for the chosen item.

## Redirects
- **A GPU-side idea when the GPU isn't the limit:** explain that it's memory, not speed (core/graphics-translation.md), and point to what is limiting.
- **The user asks to "make everything native":** use core/recomp-patterns.md ("by inclusive wall share") and the flat-profile point.
