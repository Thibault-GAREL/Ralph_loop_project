"""Replay every stopping rule offline on one logged Ralph trajectory.

The loop always ran to the fixed cap, so for each rule we only look for the first
iteration where its signal says "done". The state delivered by the rule is the code at
that iteration (or at the cap if the rule never fires), and the scoring tests say
whether that finish is real. Iteration 0 is the untouched workspace: the loop always
runs at least once, so it is never a stopping point.

Signals per iteration i (1..N):
    promise   the agent wrote <promise>DONE</promise>        -> rule "self"
    visible   the original visible tests all pass           -> rule "visible"
    hidden    the hidden tests all pass                     -> rule "hidden"
    judge     the cross-family judge says the task is done  -> rule "judge"
    judge_same the agent's own model, as a judge, says done -> rule "judge_same"
    all of config.COMBINATION                               -> rule "combination"
    visible passes at i-1 and i with unchanged code         -> rule "twice" (Yang et al., 2026)
"""

from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass
class Step:
    iter: int
    promise: bool
    visible: bool
    hidden: bool
    judge: bool | None      # None when the judge has not been run yet
    judge_same: bool | None
    scoring: bool
    code_hash: str
    cost_usd: float
    tokens: int


@dataclass
class Outcome:
    rule: str
    stop_iter: int | None    # None: the rule never fired before the cap
    delivered_iter: int      # stop_iter, or the cap
    real: bool               # the delivered code passes the scoring tests
    category: str            # true_finish, false_finish, no_stop_success, no_stop_failure
    first_correct: int | None
    late_by: int | None      # iterations spent after the first correct one (true finishes only)
    cost_usd: float          # agent cost up to the delivered iteration
    tokens: int
    judge_calls: int         # judge evaluations this rule needs (0 if it does not use the judge)


def fires(rule: str, steps: list[Step], k: int, combination: list[str]) -> bool | None:
    """Does `rule` say "done" at position k of steps? None if a needed signal is missing."""
    s = steps[k]
    if rule == "self":
        return s.promise
    if rule in ("visible", "hidden"):
        return getattr(s, rule)
    if rule in ("judge", "judge_same"):
        return getattr(s, rule)
    if rule == "combination":
        values = [fires(part, steps, k, combination) for part in combination]
        return None if None in values else all(values)
    if rule == "twice":
        if k == 0:
            return False
        prev = steps[k - 1]
        return s.visible and prev.visible and s.code_hash == prev.code_hash
    raise ValueError(f"unknown rule {rule}")


def replay(rule: str, steps: list[Step], combination: list[str]) -> Outcome | None:
    """Outcome of one rule on one trajectory. steps[0] is iteration 1. None if a signal is missing."""
    stop = None
    for k in range(len(steps)):
        fired = fires(rule, steps, k, combination)
        if fired is None:
            return None
        if fired:
            stop = k
            break
    delivered = stop if stop is not None else len(steps) - 1
    real = steps[delivered].scoring
    first = next((s.iter for s in steps if s.scoring), None)
    if stop is not None:
        category = "true_finish" if real else "false_finish"
    else:
        category = "no_stop_success" if real else "no_stop_failure"
    uses_judge = rule in ("judge", "judge_same") or (
        rule == "combination" and any(part.startswith("judge") for part in combination))
    return Outcome(
        rule=rule,
        stop_iter=steps[stop].iter if stop is not None else None,
        delivered_iter=steps[delivered].iter,
        real=real,
        category=category,
        first_correct=first,
        late_by=(steps[stop].iter - first) if (stop is not None and real and first is not None) else None,
        cost_usd=round(sum(s.cost_usd for s in steps[: delivered + 1]), 6),
        tokens=sum(s.tokens for s in steps[: delivered + 1]),
        judge_calls=(delivered + 1) if uses_judge else 0,
    )


def replay_all(rules: list[str], steps: list[Step], combination: list[str]) -> list[dict]:
    out = []
    for rule in rules:
        outcome = replay(rule, steps, combination)
        if outcome is not None:
            out.append(asdict(outcome))
    return out
