# 2026-11-30 — Noise control: one warning, then +15 per click

Spec: [../../planning/specs/06-noise-control.md](../../planning/specs/06-noise-control.md)

## What's new

- **🔊 Too loud! button** in the reward bar (class-wide — works with no
  student selected).
- The **first click each day is the class's one warning** (yellow banner +
  the gentle sad-face sound). After that, the gloves are off: **every click
  adds 15 points to the current dance-break goal**, so a noisy class has to
  earn longer before it gets to dance.
- Winning the dance break **pays the penalty off** — the next goal is the
  normal 65 again (plus any new strikes). A new day starts with a fresh
  warning and no penalty.
- The goal meter shows the noise status: warning available, or warning used
  with the strike count and the extra points on the current goal.
- Teachers can forgive: **"Clear today's noise strikes"** in the ⚙ goal
  settings (and "Restart today's goals" clears them too).
- Penalty size is configurable: `src/config.js → noise.penaltyPoints`
  (default 15).

## How it works

- Clicks are an append-only `noiseLog` (`{ id, day, ts }`, unique ids)
  inside `rewards.<class>.goal`, so cloud sync keeps every click from every
  device — same pattern as the dance-break `roundLog`.
- Pure rules in `src/logic.js` (`noiseState`, extended `goalState`); each won
  round records the `penalty` it was won with, and only unpaid strikes raise
  the current target. Old data needs no migration.
- Cache-bust bumped to `?v=32`.

## Tests

- 9 new unit tests (`tests/logic.test.js`, "Noise control" section).
- 7 new end-to-end checks in `tests/browser-smoke.js` driving the real
  button: warning-only first click, +30 after two strikes, pay-off on win,
  post-win strike, and teacher clearing.
