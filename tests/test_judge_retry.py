"""A failed call to the judge is asked again and never counted as a refusal."""

import json

import src.judge as judge


def make_run(tmp_path, verdicts):
    (tmp_path / "workspace").mkdir()
    (tmp_path / "iterations.jsonl").write_text(
        "".join(json.dumps({"iter": i, "task_id": "x"}) + "\n" for i in range(1, len(verdicts) + 1)))
    (tmp_path / "judge_same.jsonl").write_text("".join(
        json.dumps({"iter": i, "verdict": v, "done": v == "DONE", "reason": "old", "seconds": 1}) + "\n"
        for i, v in enumerate(verdicts, 1)))


def patch(monkeypatch, answers):
    calls = []

    def ask(prompt):
        calls.append(prompt)
        return {"verdict": answers[len(calls) - 1], "reason": "new", "seconds": 1}

    monkeypatch.setattr(judge, "ask_claude_on_pi", ask)
    monkeypatch.setattr(judge, "build_prompt", lambda *a: "prompt")
    monkeypatch.setattr(judge, "RETRY_WAIT_S", 0)
    monkeypatch.setattr(judge.subprocess, "run", lambda *a, **k: None)
    return calls


def test_only_failed_calls_are_asked_again(tmp_path, monkeypatch):
    make_run(tmp_path, ["NOT_DONE", "ERROR", "DONE"])
    calls = patch(monkeypatch, ["ERROR", "DONE"])
    rows = judge.judge_run(tmp_path, "judge_same")
    assert len(calls) == 2
    assert [r["verdict"] for r in rows] == ["NOT_DONE", "DONE", "DONE"]
    assert [r["reason"] for r in rows] == ["old", "new", "old"]


def test_a_lasting_failure_is_not_a_refusal(tmp_path, monkeypatch):
    make_run(tmp_path, ["ERROR"])
    patch(monkeypatch, ["ERROR"] * judge.MAX_TRIES)
    assert judge.judge_run(tmp_path, "judge_same")[0]["done"] is None
