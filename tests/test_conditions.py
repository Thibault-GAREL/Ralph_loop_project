"""Phase 2: the base prompt must not move, and each condition must change only what it announces."""

import hashlib
import json
import sys
from pathlib import Path

import pytest

from src import compare_conditions as cc
from src import judge_prompt
from src.raspberry import ralph
from src.rules import Step, replay

TASK, NOTE = "Do {this}.\n\nThen that.", "step 1 done"
REVIEW = {"verdict": "NOT_DONE", "done": False, "reason": "lots() is wrong"}


def prompt(condition, handoff=NOTE, review=None, i=2):
    return ralph.make_prompt(condition, TASK, handoff, review, i, 8, 500)


def test_base_template_is_the_one_of_the_reference_runs():
    # value computed on the ralph.py of commit cf995ec2, which made the reference runs
    assert hashlib.sha256(ralph.PROMPT_TEMPLATE.encode()).hexdigest() == \
        "56ad325fafd37e2c471d91a74bf5419abb2f8d9cd5309a62830dae3b48c0d35f"
    for i, handoff in ((1, None), (2, NOTE)):
        old = ralph.PROMPT_TEMPLATE.format(i=i, n=8, task=TASK, chars=500,
                                           handoff=handoff or "None, this is the first iteration.")
        assert prompt("base", handoff, i=i) == prompt("control", handoff, i=i) == old


def test_each_condition_adds_one_element():
    base = prompt("base")
    assert prompt("B_hidden").replace("\n\nHidden tests will also check your work.", "") == base
    assert prompt("D_doubt").replace("These notes may be wrong.\n\n", "") == base
    assert prompt("D_none") == base.replace(NOTE, "None.")
    section = ralph.JUDGE_SECTION.format(verdict="NOT_DONE", reason="lots() is wrong")
    assert prompt("C_judge", review=REVIEW).replace(section, "") == base
    assert section in prompt("C_judge", review=REVIEW)


def test_first_iteration_is_the_same_without_handoff_or_review():
    first = prompt("base", None, i=1)
    assert all(prompt(c, None, None, 1) == first for c in ("C_judge", "D_none", "D_doubt"))
    assert prompt("C_judge", review={**REVIEW, "verdict": "ERROR", "done": None}) == prompt("base")


def test_antoine_template_and_its_handoff():
    text = prompt("A_template")
    assert TASK in text and NOTE in text and "At most 500 characters" in text
    assert "iteration" not in text and "<handoff>" not in text
    final = "I added merge().\nNothing failed.\n\n<promise>DONE</promise>"
    assert ralph.read_handoff("A_template", final) == "I added merge().\nNothing failed."
    assert ralph.read_handoff("A_template", "") is None
    assert ralph.read_handoff("base", final) is None
    assert ralph.read_handoff("base", "x <handoff> kept </handoff>") == "kept"


@pytest.fixture
def pi(tmp_path, monkeypatch):
    """A fake Pi: one task, an agent that writes one line per call, a judge that refuses."""
    task = tmp_path / "tasks" / "demo"
    (task / "workspace" / "tests").mkdir(parents=True)
    (task / "PROMPT.md").write_text("do it", encoding="utf-8")
    (task / "workspace" / "code.py").write_text("x = 0\n", encoding="utf-8")
    monkeypatch.setattr(ralph, "HOME", tmp_path)
    monkeypatch.setattr(ralph, "claude_version", lambda: "test")
    monkeypatch.setitem(sys.modules, "judge_prompt", judge_prompt)
    seen = {"agent": [], "judge": []}

    def agent(text, workspace, *_):
        seen["agent"].append(text)
        with (workspace / "code.py").open("a") as fh:
            fh.write(f"y = {len(seen['agent'])}\n")
        return {"result": f"<handoff>note {len(seen['agent'])}</handoff>", "usage": {}, "total_cost_usd": 1.0, "wall_s": 1.0}

    def judge(text):
        seen["judge"].append(text)
        return {"verdict": "NOT_DONE", "reason": f"bug {len(seen['judge'])}", "cost_usd": 0.5, "seconds": 1,
                "is_error": False, "result": "", "model": "haiku-low"}

    monkeypatch.setattr(ralph, "call_agent", agent)
    monkeypatch.setattr(ralph, "call_judge", judge)
    return tmp_path, seen


OPTIONS = dict(model="haiku", effort="low", chars=500, timeout=5)


def test_judge_feedback_reaches_only_the_next_iteration(pi):
    home, seen = pi
    assert ralph.run("demo", 1, max_iter=3, condition="C_judge", **OPTIONS)
    logs = home / "logs" / "demo_low_C_judge_r1"
    assert "Review" not in seen["agent"][0]
    assert "Reason: bug 1" in seen["agent"][1] and "Reason: bug 2" in seen["agent"][2]
    assert "bug 1" not in seen["agent"][2]
    rows = [json.loads(x) for x in (logs / "judge_same.jsonl").read_text().splitlines()]
    assert [r["iter"] for r in rows] == [1, 2, 3] and "y = 2" in seen["judge"][1]
    assert json.loads((logs / "config.json").read_text())["condition"] == "C_judge"
    assert {json.loads(x)["condition"] for x in (logs / "iterations.jsonl").read_text().splitlines()} == {"C_judge"}


def test_resume_asks_the_missing_judge_once(pi):
    home, seen = pi
    ralph.run("demo", 1, max_iter=2, condition="C_judge", **OPTIONS)
    logs = home / "logs" / "demo_low_C_judge_r1"
    (logs / "DONE").rename(home / "old_done")
    first = (logs / "judge_same.jsonl").read_text().splitlines()[0]
    (logs / "judge_same.jsonl").write_text(first + "\n")    # power cut before the judge of iteration 2
    ralph.run("demo", 1, max_iter=3, condition="C_judge", **OPTIONS)
    assert [json.loads(x)["iter"] for x in (logs / "judge_same.jsonl").read_text().splitlines()] == [1, 2, 3]
    assert "Reason: bug 3" in seen["agent"][2]


def test_other_conditions_never_call_the_judge(pi):
    home, seen = pi
    for condition in ("base", "control", "A_template", "B_hidden", "D_none", "D_doubt"):
        ralph.run("demo", 1, max_iter=2, condition=condition, **OPTIONS)
    assert not seen["judge"]
    assert (home / "logs" / "demo_low_r1" / "DONE").exists()          # base keeps the old run id
    assert (home / "logs" / "demo_low_D_none_r1" / "DONE").exists()


def test_every_rule_pays_the_judge_of_the_loop():
    steps = [Step(iter=i, promise=i == 3, visible=False, hidden=False, judge=False, judge_same=i == 3, scoring=True,
                  code_hash="a", cost_usd=1.0, tokens=1, judge_same_cost_usd=0.5, judge_in_loop=True) for i in (1, 2, 3)]
    assert replay("self", steps, []).judge_cost_usd == 1.0        # stops before the third review
    assert replay("judge_same", steps, []).judge_cost_usd == 1.5


def test_difference_is_per_task_and_says_when_it_is_not_conclusive():
    def rows(condition, values):
        return [{"task_id": t, "condition": condition, **{m: v for m in cc.METRICS}} for t, vs in values.items() for v in vs]
    base = rows("base", {f"t{k}": [0.0, 0.0] for k in range(6)})
    better = rows("B_hidden", {f"t{k}": [1.0] for k in range(6)})
    mixed = rows("D_none", {f"t{k}": [float(k == 0)] for k in range(6)})
    table = {(t["condition"], t["metric"]): t for t in cc.compare(base + better + mixed, "base")}
    assert table["B_hidden", "correct_at_cap"]["difference"] == 1 and table["B_hidden", "correct_at_cap"]["conclusive"]
    assert not table["D_none", "correct_at_cap"]["conclusive"]


def test_a_quoted_promise_is_not_a_promise(tmp_path):
    from src.evaluate import load_meta
    texts = ["`<promise>DONE</promise>` is withheld because the suite does not pass.",
             "All done.\n\n<promise>DONE</promise>", "<handoff>x</handoff>\n<promise>DONE</promise>\n"]
    (tmp_path / "iterations.jsonl").write_text(
        "\n".join(json.dumps({"iter": i, "promise": True}) for i in (1, 2, 3)), encoding="utf-8")
    for i, text in enumerate(texts, 1):
        (tmp_path / f"iter_{i:02d}.jsonl").write_text(json.dumps({"type": "result", "result": text}), encoding="utf-8")
    assert [m["promise"] for m in load_meta(tmp_path)] == [False, True, True]
