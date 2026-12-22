"""An interrupted run must resume from the last recorded snapshot, without the half-done work."""

import json

from src.raspberry import ralph


def test_resume_drops_half_done_iteration(tmp_path, monkeypatch):
    task = tmp_path / "tasks" / "demo"
    (task / "workspace").mkdir(parents=True)
    (task / "PROMPT.md").write_text("do it", encoding="utf-8")
    (task / "workspace" / "code.py").write_text("x = 0\n", encoding="utf-8")
    monkeypatch.setattr(ralph, "HOME", tmp_path)
    prompts = []

    def fake_agent(prompt, workspace, transcript, model, effort, timeout):
        prompts.append(prompt)
        with (workspace / "touched.txt").open("a") as fh:
            fh.write("x\n")
        return {"result": f"<handoff>note {len(prompts)}</handoff>", "usage": {}, "total_cost_usd": 0.0, "wall_s": 1.0}

    monkeypatch.setattr(ralph, "call_agent", fake_agent)
    options = dict(model="haiku", effort="low", chars=500, timeout=5)
    ralph.run("demo", 1, max_iter=2, **options)
    work, logs = tmp_path / "work" / "demo_low_r1", tmp_path / "logs" / "demo_low_r1"

    (logs / "DONE").rename(tmp_path / "old_done")          # as if the power went off during iteration 3
    (work / "half_done.txt").write_text("partial")
    (work / "code.py").write_text("broken")
    ralph.run("demo", 1, max_iter=4, **options)

    assert len((work / "touched.txt").read_text().splitlines()) == 4
    assert not (work / "half_done.txt").exists()
    assert (work / "code.py").read_text().strip() == "x = 0"
    assert [json.loads(x)["iter"] for x in (logs / "iterations.jsonl").read_text().splitlines()] == [1, 2, 3, 4]
    assert "note 2" in prompts[2]                          # the handoff survives the interruption
    assert ralph.git(work, "tag").split() == [f"iter-{i:02d}" for i in range(5)]
    assert list((tmp_path / "work").glob("demo_low_r1_interrupted_*"))
