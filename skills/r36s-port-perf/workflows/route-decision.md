# Route decision: should this port change route?

**Use when:**
- a plateau signal from core/routes.md holds;
- or the user asks why another port (e.g. the PSP one) is so much faster;
- or the user asks whether to "do it the PSP way", rewrite the renderer, or retarget an engine.

## Steps
1. **Establish the gap:** the limiting path in ms on the device vs 33.3 ms (or the chosen cap), at p50 and p90.
2. **Estimate route A's remaining headroom.**
   - Sum the open items' expected savings, discounted for overlap. Mark them as estimates.
   - Note which of them need weeks of verify-mode work (MW's N1: effort 9).
3. **Estimate route B** (core/routes.md, "How to compare routes"):
   - The world path's share × the limiting thread's ms, minus the native renderer's cost.
   - List what must be matched by hand: materials, lighting, wet roads, time of day, weather, animated world pieces.
   - Check what already exists:
     - for NFSU2, the PSP converters already parse its world (Xbox/PS2 layouts; the PC layouts must be verified);
     - for MW and Burnout 3, there's nothing yet.
4. **Check route C′ availability.**
   - Does a native engine exist for this game?
   - Is its source available? The PSP engine's source isn't in `pessoal-nfsu2-psp-beta`: **ask the user**.
5. **Write the decision as options.**
   - Use templates/tradeoff-decision.md, with columns for ceiling, fidelity risk, effort and first milestone.
   - Recommend one, with its cheapest proof:
     - Route B's proof is the far shell (playbooks/far-shell.md), which validates the world converter, native draw injection and look matching on a small slice.
     - Route C′'s proof is the PSP engine booting on Linux with a stub renderer.
6. **Record the user's decision** in the port's backlog and its profile ("Route" section).

## Output
- A one-page comparison: route, ceiling, fidelity, effort, first milestone, proof step.
- The recommendation.
- The question for the user.
