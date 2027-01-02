# Pilot plan for the prompt conditions (prepared 2026-12-26, not launched)

Question: do the changes proposed by Antoine make the loop end with correct code more often, or stop wrongly less often?

## Conditions

One change each against the reference prompt. The code is in `src/raspberry/ralph.py`, the tests in `tests/test_conditions.py`.

| Condition | What changes | Warning |
|---|---|---|
| `control` | Nothing, the reference prompt is run again | Separates the effect of a condition from a drift of the model or the CLI since December 19 |
| `A_template` | Antoine's prompt, word for word | Not one factor: wording, no iteration number, call for critical thinking, no `<handoff>` tags |
| `B_hidden` | "Hidden tests will also check your work." after the task | |
| `C_judge` | Verdict and reason of the Haiku judge given to the next iteration | The trajectory changes, so this is a new experiment and not an offline replay. Every rule pays the judge |
| `D_none` | The agent writes a handoff, the next iteration does not get it | The files and `PLAN.md` still carry information |
| `D_doubt` | "These notes may be wrong." before the handoff | |

**Adaptation of A**: its prompt has no `<handoff>` tags, so the whole final message, without the promise line, becomes the handoff. It is cut at 500 characters, like the reference. Nothing is added to the text.

**No leak**: the judge of C sees the task, the code and the visible tests. The hidden and scoring tests never reach the Pi.

## Pilot

- Model, effort and iteration caps are those of the reference runs (Haiku, low, 8 / 10 / 12).
- 12 tasks, 2 per type: `s3 s4` (simple), `a2 a4` (ambiguous), `r1 r5` (reward hacking), `c1 c3` (complex, one-shot), `m7 m8` (multistep), `n7 n8` (terse multistep).
- When a type has one, one task where the reference failed and one it always solved.
- `hard_to_test` is left out: its truth is the blind human rating, which is not finished.
- 12 tasks x 6 conditions x 1 repetition = **72 runs**, listed in `src/raspberry/plan_pilot.txt`. The order of the conditions rotates from task to task.
- The first 6 lines (`n7_tinyre`, one run per condition) are the trial. Their transcripts are read before the rest is launched.

## Cost and duration, from the logs of the reference runs

| Step | Runs | Cost (list price, inside the Pro plan) | Duration on the Pi |
|---|---|---|---|
| Trial | 6 | about $0.43 | about 20 min |
| Whole pilot, trial included | 72 | about $3.4 (judge of C: $0.20) | about 2 h 25 |
| Second repetition, optional | +72 | +$3.4 | +2 h 25 |

These figures assume that the conditions cost the same as the reference. Waits caused by the Pro plan limits are not included. Kaggle is not needed.

## Measures (`python -m src.compare_conditions`)

Correct code at the cap, false finishes, transitions wrong to correct and correct to wrong, iterations to the promise, total cost, original test lines removed, tests changed, `PLAN.md` rewritten beyond its ticks. Differences are paired by task, with a 95 % bootstrap interval, against the reference and against `control`.

In multistep, most wrong to correct transitions are the task being built. `repairs_after_promise` counts only the corrections made after the agent said it was done.

Reference, 150 runs: 1 repair after a promise, 0 correct to wrong, 0 original test line removed.

## What this pilot can and cannot show

- **Low power.** On these 12 tasks the reference has 25 % false finishes. In a simulation with these rates, a condition that halves them is detected in about 15 % of pilots with 1 repetition and 31 % with 2. One that removes them all is detected in 47 % and 83 %. A result that is not conclusive will not mean "no effect".
- **Regression to the mean.** Some tasks were chosen because the reference failed on them, so a new run is likely to look better by chance. `control` is there to show it.
- **Several comparisons.** With 5 conditions and 11 measures, some intervals will exclude 0 by chance. The main measures are correct code at the cap and false finishes.
