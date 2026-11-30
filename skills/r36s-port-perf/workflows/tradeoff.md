# Trade-offs: decisions that belong to the user

**Use when:** a speed-up changes what the player sees or experiences:
- reflection rate;
- particles or crowds;
- AI or physics rate for distant cars;
- traffic density;
- draw distance or detail;
- resolution;
- texture quality;
- frame cap.

It also covers system settings on their device (swap, swappiness, read-ahead, THP).

## Rules
- Present options; don't decide. Default stays unchanged until the user chooses.
- Respect recorded refusals:
  - NFS: the user refused less traffic;
  - Burnout: the user requires preserved graphical quality.
- Give each option its measured or estimated saving and the evidence kind.
- Include comparable data points (psp/, other ports).
- Ship every accepted trade-off behind a switch, with a cfg entry for players.

## Steps
1. Fill templates/tradeoff-decision.md.
2. Measure each option's saving where possible, before asking. Captures or screenshots at fixed spots help the user decide.
3. Ask. Record the decision in the backlog (who decided, when, which option).
