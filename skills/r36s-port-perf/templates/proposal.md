# Proposal: <short name>

| Field | Value |
|---|---|
| Port | <port profile name> |
| Limiting path today | <thread / layer>, <ms per frame>, evidence <kind, date> |
| Playbook | <a playbook from playbooks/README.md, or "new"> |
| Trade-off | none / visual / gameplay / system setting (needs the user's approval: yes/no) |

## Problem
What costs time, where, measured how (cite the profile, log or backlog line).

## Idea
What changes, in one paragraph. Which class: remove units / cheaper units / move units / lower the target (core/method.md).

## Estimate
- Units affected per frame × cost per unit = expected saving on the limiting path (core/cost-model.md)
- What it adds back (new draws, uploads, memory)
- Expected effect on the p90 frame and on % of frames on time; whether it crosses a vblank boundary
- Confidence: device-measured inputs / VM / estimate

## Plan
Steps, files touched, switch name and values, logs added.

## Verification
Differential checks (verify mode, randomised tests), rendering checks, device runs (scenes, number of runs), acceptance threshold.

## Risks and rollback
What could break, how it would show, how the switch restores the original.

## Not doing
Alternatives considered and why not (link core/tried-and-failed.md when relevant).
