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
    judge_cost_usd: float = 0.0        # price of the cross-family judge call of this iteration (0 on Kaggle's free GPU)
    judge_same_cost_usd: float = 0.0   # price of the Haiku judge call of this iteration
    judge_in_loop: bool = False        # condition C: the Haiku verdict feeds the next iteration, every rule pays it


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
    judge_cost_usd: float    # price of these evaluations
    total_cost_usd: float    # agent plus judge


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
    parts = combination if rule == "combination" else [rule]
    judges = [part for part in parts if part in ("judge", "judge_same")]
    done = steps[: delivered + 1]
    agent_cost = sum(s.cost_usd for s in done)
    judge_cost = sum(getattr(s, f"{name}_cost_usd") for s in done for name in judges)
    if "judge_same" not in judges:   # the verdicts already given to the agent, before the delivered iteration
        judge_cost += sum(s.judge_same_cost_usd for s in done[:-1] if s.judge_in_loop)
    return Outcome(
        rule=rule,
        stop_iter=steps[stop].iter if stop is not None else None,
        delivered_iter=steps[delivered].iter,
        real=real,
        category=category,
        first_correct=first,
        late_by=(steps[stop].iter - first) if (stop is not None and real and first is not None) else None,
        cost_usd=round(agent_cost, 6),
        tokens=sum(s.tokens for s in done),
        judge_calls=len(done) * len(judges),
        judge_cost_usd=round(judge_cost, 6),
        total_cost_usd=round(agent_cost + judge_cost, 6),
    )


def replay_all(rules: list[str], steps: list[Step], combination: list[str]) -> list[dict]:
    out = []
    for rule in rules:
        outcome = replay(rule, steps, combination)
        if outcome is not None:
            out.append(asdict(outcome))
    return out
