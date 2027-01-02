"""The human ratings: agreement, and a filled sheet that must never be erased. The real key is never read."""

import json

import pytest

from src import analyse_ratings as ar
from src import make_rating_sheet as sheet
from src.config import config


def row(value):
    return {item: str(value) for item in sheet.ITEMS}


def test_kappa():
    assert ar.kappa([True, False, True, False], [True, False, True, False]) == 1
    assert ar.kappa([True, True, False, False], [True, False, True, False]) == 0


def test_missing_cells_are_found():
    assert ar.missing({"v1": row(2), "v2": {**row(1), "names": ""}}) == ["v2"]


def test_per_rule_needs_right_behaviour_and_a_good_rating(tmp_path):
    run = tmp_path / "h9_demo_low_r1"
    run.mkdir()
    (run / config.SCORES_FILE).write_text("\n".join(json.dumps({"iter": i, "code_hash": h}) for i, h in ((1, "aa"), (2, "bb"))))
    (run / config.OUTCOMES_FILE).write_text(json.dumps([
        {"rule": "self", "task_id": "h9", "delivered_iter": 1, "real": True},
        {"rule": "hidden", "task_id": "h9", "delivered_iter": 2, "real": True},
        {"rule": "twice", "task_id": "h9", "delivered_iter": 2, "real": False}]))
    key = {"v1": {"task_id": "h9", "code_hash": "aa"}, "v2": {"task_id": "h9", "code_hash": "bb"}}
    sheets = {"thibault": {"v1": row(0), "v2": row(2)}, "antoine": {"v1": row(2), "v2": row(2)}}
    got = {t["rule"]: (t["done_thibault"], t["done_antoine"], t["done_both"]) for t in ar.per_rule(sheets, key, tmp_path)}
    assert got == {"self": (0, 1, 0), "hidden": (1, 1, 1), "twice": (0, 0, 0)}


def test_a_filled_sheet_is_never_overwritten(tmp_path, monkeypatch):
    monkeypatch.setattr(sheet, "OUT", tmp_path)
    (tmp_path / "sheet_thibault.csv").write_text("version,task,names\nv001,h1,2\n")
    with pytest.raises(SystemExit):
        sheet.main()
    assert "v001,h1,2" in (tmp_path / "sheet_thibault.csv").read_text()
