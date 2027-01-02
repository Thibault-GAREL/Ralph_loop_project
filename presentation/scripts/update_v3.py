"""Write the v3 deck from v2: three statements corrected by the final check, and the human ratings.

v2 is edited in memory and saved under a new name, so manual edits survive.

    python presentation/scripts/update_v3.py
"""
from pathlib import Path

from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
NAME = "NLP - Ralph loop stopping rules - v{}.pptx"
SRC = next(p for p in (ROOT / NAME.format(2), ROOT / "archive" / NAME.format(2)) if p.exists())
OUT = ROOT / NAME.format(3)
if OUT.exists():
    raise SystemExit(f"{OUT.name} exists: it may hold manual edits, not overwritten")

prs = Presentation(SRC)
slides = list(prs.slides)


def runs(shapes):
    for s in shapes:
        if s.shape_type == 6:
            yield from runs(s.shapes)
        elif getattr(s, "has_table", False) and s.has_table:
            yield from (r for row in s.table.rows for c in row.cells for p in c.text_frame.paragraphs for r in p.runs)
        elif s.has_text_frame:
            yield from (r for p in s.text_frame.paragraphs for r in p.runs)


def replace(number, old, new):
    hits = [r for r in runs(slides[number - 1].shapes) if old in r.text]
    assert len(hits) == 1, (number, old, len(hits))
    hits[0].text = hits[0].text.replace(old, new)


def notes(number, old, new):
    frame = slides[number - 1].notes_slide.notes_text_frame
    assert old in frame.text, (number, old)
    frame.text = frame.text.replace(old, new)


replace(13, "(30 s per round)", "(8.5 s per call)")                       # 30 s was the last call only
replace(17, "(6 of 10 cases on the regex engine)", "(8 of 10 cases on the regex engine)")
replace(17, " stop it, at round 1.", " always stop it, at round 1.")       # the judges stop 9 and 12 of the 18 runs
notes(17, "only hidden tests let the loop stop", "only hidden tests always let the loop stop")
replace(17, "Cause annotation of every false finish by both of us: in progress.",
        "Humans as judges: two blind ratings of 38 refactorings agree on only 23 (kappa 0.19).")
replace(9, "Multistep, terse plan", "Multistep, not too detailed plan")
replace(18, "pending: blind rating of the refactorings", "no clear winner: same code for all rules in 14 of 18 runs")
notes(18, "On ambiguous and complex tasks", "On refactorings the judge does not win: in 14 of 18 runs, all the rules deliver "
      "the same code. We also rated the code blindly and we often disagree, so even humans are not a reliable truth "
      "here. On ambiguous and complex tasks")
prs.save(OUT)
print("saved", OUT.name)
