# Plan: turn a chosen item into a proposal

**Use when:** an item is chosen (by triage or by the user) and it needs a design before code.

## Steps
1. If a playbook exists for it, follow it: its Preconditions, Steps, Toggle and logs, and Acceptance become the plan's skeleton.
2. Fill in templates/proposal.md:
   - the estimate from core/cost-model.md;
   - the switch name in the port's convention;
   - the verification from core/recomp-patterns.md and core/measuring.md.
3. Check feasibility in the code before promising anything:
   - locate the functions and data;
   - check the hook mechanism and the exe variants;
   - check memory headroom (core/hardware.md: ~550–650 MB usable).
4. If it involves a trade-off, prepare templates/tradeoff-decision.md and stop for the user's choice.
5. Break the work into steps that each leave the build working with the feature off by default. Order them so the cheapest measurement that could kill the idea comes first.

## Output
The filled proposal (in chat, or as a file in the port's `docs/` if the user wants it kept), and the first step.
