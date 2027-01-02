"""The replay is the core of the analysis: each rule is checked on hand-made trajectories."""

from src.rules import Step, replay, replay_all

COMBO = ["visible", "hidden", "judge"]


def step(i, promise=False, visible=False, hidden=False, judge=False, scoring=False, code="a", cost=1.0):
    return Step(iter=i, promise=promise, visible=visible, hidden=hidden, judge=judge, judge_same=judge,
                scoring=scoring, code_hash=code, cost_usd=cost, tokens=100)


def test_self_rule_false_finish():
    steps = [step(1, promise=True, visible=True), step(2, visible=True, hidden=True, scoring=True)]
    out = replay("self", steps, COMBO)
    assert out.stop_iter == 1
    assert out.category == "false_finish"
    assert out.cost_usd == 1.0
    assert out.first_correct == 2


def test_hidden_rule_true_finish_and_cost():
    steps = [step(1, visible=True), step(2, visible=True, hidden=True, scoring=True), step(3, scoring=True)]
    out = replay("hidden", steps, COMBO)
    assert (out.stop_iter, out.category, out.late_by, out.cost_usd, out.tokens) == (2, "true_finish", 0, 2.0, 200)


def test_rule_that_never_fires_delivers_the_cap():
    steps = [step(1), step(2), step(3, scoring=True)]
    out = replay("visible", steps, COMBO)
    assert out.stop_iter is None
    assert out.delivered_iter == 3
    assert out.category == "no_stop_success"
    assert out.cost_usd == 3.0


def test_late_finish():
    steps = [step(1, scoring=True), step(2, scoring=True, judge=True)]
    out = replay("judge", steps, COMBO)
    assert (out.category, out.late_by, out.judge_calls) == ("true_finish", 1, 2)


def test_combination_needs_every_signal():
    steps = [step(1, visible=True, hidden=True), step(2, visible=True, hidden=True, judge=True, scoring=True)]
    out = replay("combination", steps, COMBO)
    assert out.stop_iter == 2
    assert out.judge_calls == 2


def test_missing_judge_skips_the_rule():
    steps = [step(1, visible=True)]
    steps[0].judge = None
    assert replay("judge", steps, COMBO) is None
    assert replay("combination", steps, COMBO) is None
    assert [o["rule"] for o in replay_all(["self", "visible", "judge"], steps, COMBO)] == ["self", "visible"]


def test_twice_needs_same_code_passing_two_iterations():
    changed = [step(1, visible=True, code="a"), step(2, visible=True, code="b"), step(3, visible=True, code="b")]
    assert replay("twice", changed, COMBO).stop_iter == 3
    first_alone = [step(1, visible=True, code="a")]
    assert replay("twice", first_alone, COMBO).stop_iter is None


def test_judge_calls_are_paid_by_the_rules_that_use_them():
    steps = [step(1, visible=True, hidden=True), step(2, visible=True, hidden=True, judge=True, scoring=True)]
    for s in steps:
        s.judge_cost_usd, s.judge_same_cost_usd = 0.5, 0.25
    costs = {rule: replay(rule, steps, COMBO) for rule in ("visible", "judge", "judge_same", "combination")}
    assert [(o.cost_usd, o.judge_cost_usd, o.total_cost_usd) for o in costs.values()] == [
        (1.0, 0.0, 1.0), (2.0, 1.0, 3.0), (2.0, 0.5, 2.5), (2.0, 1.0, 3.0)]
