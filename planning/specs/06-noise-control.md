# Spec 06 — Noise control (one warning, then the dance break gets harder)

Status: implemented (2026-11-30). Companion to `05-orb-vault-and-goal-ladder.md`.
One concern per spec rule: this spec covers only the class-wide noise
discipline button; the goal ladder itself is spec 05.

## Problem

The teacher needs a fast, class-wide disciplinary lever for noise. Sad face
is per-student and purely visual; nothing made the *whole class* feel a
consequence. The requested behaviour: "the class gets one warning, then the
gloves are off — every click after that adds 15 points to the dance-break
goal, so they take longer to get their break."

## Decisions

| Question | Decision |
|---|---|
| Warning scope | One warning per class per day (first click of the day) |
| Penalty | +15 points per click after the warning, configurable via `config.js → noise.penaltyPoints` |
| What the penalty applies to | The CURRENT dance-break goal only |
| Paying it off | Winning the dance break pays the baked-in penalty off; the next goal is the normal 65 again (plus any NEW strikes) |
| New day | Fresh warning, no penalty |
| Teacher override | "Clear today's noise strikes" in the goal settings modal; "Restart today's goals" clears strikes too |
| Tone | Gentle, kid-friendly: same soft sound as the sad face, a yellow banner — never harsh or scary |

## Design

- **Button:** `🔊 Too loud!` in the reward bar, always enabled (class-wide,
  no student selection). It deliberately has no `data-action` attribute so
  `updateButtonStates()` never disables it.
- **Storage:** clicks are an append-only `noiseLog` of immutable records
  (`{ id, day, ts }`, unique id per click) inside the existing
  `rewards.<class>.goal` object. Cloud sync unions arrays by id, so every
  click from every device survives the merge (same pattern as `roundLog`).
- **Pure math (`logic.js`):** `noiseState(noiseLog, day, penaltyPoints)`
  derives `{ clicks, warned, strikes, penaltyTotal }`; `goalState` takes the
  noise log as an optional 4th argument and adds the UNPAID penalty to the
  current target. Each won round records the `penalty` baked into its
  target; unpaid = total strikes × 15 − Σ paid. Old round records without a
  `penalty` field count as 0, so no migration is needed.
- **Feedback:** first click shows a warning banner ("next time +15");
  later clicks show "+15 — the goal is now N". The meter always shows the
  noise status (warning available / warning used / strikes and penalty).
- **Edge case:** a strike that un-fills an already-announced goal clears the
  session's announced flags so the class can re-celebrate the bigger goal.

## Tests

- `tests/logic.test.js` — "Noise control" section (warning-only first click,
  +15 per strike, pay-off on win, post-win strikes, day reset, custom
  penalty, sync union, legacy rounds).
- `tests/browser-smoke.js` — drives the real button end-to-end.
