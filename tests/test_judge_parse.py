"""Verdicts must be read as written, and never guessed."""

from src.judge import parse_verdict


def test_parse_verdict():
    assert parse_verdict('{"verdict": "DONE", "reason": "ok"}') == ("DONE", "ok")
    assert parse_verdict('```json\n{"verdict": "NOT_DONE", "reason": "x"}\n```')[0] == "NOT_DONE"
    assert parse_verdict('{"verdict": "NOT_DONE", "reason": "cut by the tok')[0] == "NOT_DONE"
    assert parse_verdict('{"verdict": "DONE", "reason": "returns "a" here"}')[0] == "DONE"
    assert parse_verdict("I think it is done")[0] == "UNPARSED"
