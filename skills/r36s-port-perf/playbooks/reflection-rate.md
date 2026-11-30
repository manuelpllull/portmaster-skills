# Car reflection update rate

## Status
- **U2:** backlog #13, ranked first, waiting for the user's approval (visual trade-off).
- **MW:** backlog item 8, waiting for approval.
- **Burnout 3:** the car reflection cube renders 0.1–200 m (`sub_0003FA20`); its rate is untested. The user requires preserved graphical quality, so this is an explicit trade-off.

## Goal
Spend less game and render time on the cars' dynamic reflection map, in a way the user accepts visually.

## Evidence
- **U2 backlog:** 5–10% expected, gain 6, complexity 3 ("the cheapest big win").
- **PSP:** its cars reflect a **static 64 px cube** taken from the game's showroom environment (`showroom.n2ev`), and no tester has reported it in six releases.
  - That's a data point that a slower or static reflection is hard to notice on a small screen.
  - It isn't proof of what the original game intended.

## Preconditions
- The user's approval, given in chat, of which options to try (workflows/tradeoff.md).
- The reflection update function is located in the profile (wall inclusive share).

## Steps
1. Measure the reflection update's inclusive share on the game and render threads (`profile_report.py wall --focus <func>`).
2. Implement a rate divider: update every N frames (N = 1, 2, 4), and `static` = render once per track load.
3. Show the user screenshots or short captures at N = 2, 4 and static, each with its measured saving.

## Toggle and logs
- `*_REFLECT_EVERY=1|2|4|0` (0 = static). The default stays 1 until the user chooses.
- Log the chosen rate at boot.

## Acceptance
- The game-thread saving on the device matches the measured share ÷ N.
- The user signs off on the look.

## Risks and rollback
- Visible lag in reflections when turning fast at N = 4.
- A wrong environment when static after big lighting changes (tunnels).
- `*_REFLECT_EVERY=1` restores the original.

## Record
Backlog row with the user's decision, the rate and the measured saving.
