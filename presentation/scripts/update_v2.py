"""Write the v2 deck from v1: figures of the second scoring and one slide on the prompt pilot.

v1 is edited in place in memory and saved under a new name, never rebuilt, so manual edits survive.
Sources: outcomes_v2.json of the reference runs, docs/phase3_results.md for the new slide.

    python presentation/scripts/update_v2.py
"""
import copy
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.util import Inches

ROOT = Path(__file__).resolve().parents[1]
NAME = "NLP - Ralph loop stopping rules - v{}.pptx"
SRC = next(p for p in (ROOT / "archive" / NAME.format(1), ROOT / NAME.format(1)) if p.exists())
OUT = ROOT / NAME.format(2)
if OUT.exists():
    raise SystemExit(f"{OUT.name} exists: it may hold manual edits, not overwritten")

prs = Presentation(SRC)
slides = list(prs.slides)


def shapes(items):
    for s in items:
        yield s
        if s.shape_type == 6:
            yield from shapes(s.shapes)


def replace(slide, old, new):
    """Replace a text that lives in exactly one run, formatting kept."""
    hits = [r for s in shapes(slide.shapes) if s.has_text_frame
            for p in s.text_frame.paragraphs for r in p.runs if old in r.text]
    assert len(hits) == 1, (old, len(hits))
    hits[0].text = hits[0].text.replace(old, new)


def set_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def update_chart(slide, series):
    chart = next(s for s in slide.shapes if s.has_chart).chart
    data = CategoryChartData()
    data.categories = list(chart.plots[0].categories)
    for name, values, _ in series:
        data.add_series(name, values)
    chart.replace_data(data)
    texts = chart._chartSpace.xpath(".//c:dLbl//a:t")
    labels = [x for _, _, shown in series for x in shown]
    assert len(texts) == len(labels)
    for node, label in zip(texts, labels):
        node.text = label


def cell(c, text):
    c.text_frame.paragraphs[0].runs[0].text = text


def copy_style(target, source, text):
    """Give a cell the look of another one, with its own text."""
    new = copy.deepcopy(source._tc)
    target._tc.getparent().replace(target._tc, new)
    new.xpath(".//a:r/a:t")[0].text = text


def table_of(slide):
    return next(s for s in slide.shapes if s.has_table).table


s11, s12, s13, s14, s16, s17 = (slides[i - 1] for i in (11, 12, 13, 14, 16, 17))

# 11. one-shot
replace(s11, "against 2 regressions.", "and no regression.")
replace(s11, "7 false finishes", "6 false finishes")

# 12. multistep
replace(s12, "False finishes out of 60 multistep runs (full and terse plans together).",
        "False finishes out of 60 multistep runs. For visible tests, 10 of the 13 come from the regex engine.")
values = [8, 13, 9, 8, 2, 1, 8]      # agent, visible, hidden, Haiku, Qwen, combination, twice
update_chart(s12, [("False finishes", values, [str(v) for v in values])])
set_notes(s12, "With a multistep plan, the picture changes. The visible tests are the worst rule: thirteen false finishes "
               "out of sixty, against eight for the agent alone. But ten of the thirteen come from one task family, the "
               "regex engine, so we do not generalise. There, the tests of the last step, about invalid input, already "
               "pass before that step is written. The agent, who follows the plan, only says done when every step is "
               "ticked. The Qwen judge and the combination look good here only because they almost never stop.")

# 13. cost table
t = table_of(s13)
one, multi = [9, 9, 8, 9, 8, 8, 8], [8, 13, 10, 8, 10, 8, 8]
for i in range(7):
    copy_style(t.cell(i + 1, 1), t.cell(7, 1), f"{one[i]} / 90")   # 8 or 9 everywhere: no colour
    cell(t.cell(i + 1, 3), f"{multi[i]} / 60")
replace(s13, "Differences are small (1 to 6 runs)", "Differences are small (0 to 5 runs)")
set_notes(s13, "Here is reliability against cost. On one-shot tasks, all rules deliver eight or nine wrong codes out of "
               "ninety, and hidden tests are the cheapest, because they stop at round one even on the trap tasks. On "
               "multistep tasks, no rule does better than the agent alone, with eight wrong codes, and the visible tests "
               "deliver thirteen. The Qwen judge and the combination cost thirty percent more, because they rarely stop, "
               "and the Haiku judge adds half again. The differences stay small.")

# 14. judges
replace(s14, "Judges: neither one sees subtle bugs", "Judges: two opposite failures")
update_chart(s14, [("Accepts correct code", [93, 44, 97, 19], ["93%", "44%", "97%", "19%"]),
                   ("Accepts wrong code", [74, 57, 5, 3], ["74%", "57%", "5%", "3%"])])
replace(s14, "Sees a missing step, misses a ", "Accepts 31 of 42 wrong rounds on one-shot tasks. Yet it named the ")
replace(s14, "subtle bug", "real bug")
replace(s14, ": accepts 41 of 53 wrong rounds on one-shot tasks.", " in 7 of 8 runs that our first truth tests had missed.")
replace(s14, "Refuses 82 %", "Refuses 81 %")
replace(s14, "In 47 of 57 correct runs", "In 42 of 52 correct runs")
set_notes(s14, "The two judges fail in opposite ways. Haiku, the agent's own model, is optimistic: on one-shot tasks it "
               "accepts three wrong codes out of four. Yet when we checked its refusals by running the code, it had "
               "named a real bug in seven of the eight runs that our first truth tests had missed. This count favours "
               "Haiku, because we searched where a judge refused. Qwen, from another family, is pessimistic. It invents "
               "bugs in correct code, so on multistep tasks it blocks the loop until the cap. Both judges read the code "
               "without running it.")

# 16. why
replace(s16, "(5 of 9 cases on the regex engine)", "(6 of 10 cases on the regex engine)")
replace(s16, "Neither one finds a subtle bug.", "Subtle bugs often pass.")

# 17. take-aways
t = table_of(s17)
assert "2 to 5" in t.cell(2, 2).text
cell(t.cell(2, 2), "no clear winner (2 or 3 wrong of 18)")
replace(s17, "42 tasks written with an AI and checked by mutants, small differences with wide intervals, judges without code execution.",
        "42 tasks written with an AI, small differences. Rejecting every mutant did not prove our truth tests: we still "
        "found holes. Judges never run the code. No rule can save an agent that never finds the solution.")
set_notes(s17, s17.notes_slide.notes_text_frame.text.replace(
    "The main limits: one agent, tasks written with an AI, and small differences.",
    "The main limits: one agent, tasks written with an AI, and small differences. Our truth tests rejected every mutant "
    "and still had holes, which we fixed. And a stopping rule only chooses when to stop: it cannot save an agent that "
    "never finds the right solution."))
assert "still had holes" in s17.notes_slide.notes_text_frame.text

# new slide after 14, copied from 13
new = prs.slides.add_slide(s13.slide_layout)
for s in list(new.shapes):
    s._element.getparent().remove(s._element)
for s in s13.shapes:
    new.shapes._spTree.append(copy.deepcopy(s._element))
replace(new, "Reliability against cost", "Can a better prompt help?")
replace(new, "Wrong code delivered (stopped or at the cap) and cost per run in US cents, Haiku judge included.",
        "72 new runs: 12 tasks, 6 prompts. Cost of a full run in US cents, judge included.")
t = table_of(new)
rows = [("Prompt", "What changes", "Correct", "False finishes", "Cost"),
        ("Reference", "nothing, run again", "10 / 12", "3 / 12", "4.4¢"),
        ("New template", "wording, critical thinking", "11 / 12", "3 / 12", "6.0¢"),
        ("Hidden tests", "one sentence announces them", "10 / 12", "2 / 12", "4.5¢"),
        ("Judge feedback", "Haiku's verdict and reason", "10 / 12", "2 / 12", "6.1¢"),
        ("No handoff", "only the files survive", "9 / 12", "2 / 12", "5.1¢"),
        ("Doubtful handoff", "“These notes may be wrong”", "11 / 12", "1 / 12", "4.5¢")]
tbl = t._tbl
tbl.remove(tbl.tr_lst[-1])
for tr in tbl.tr_lst:
    tr.remove(tr.tc_lst[-1])
tbl.tblGrid.remove(tbl.tblGrid.gridCol_lst[-1])
for column, width in zip(t.columns, (1.9, 3.02, 1.15, 1.45, 1.1)):
    column.width = Inches(width)
for line in t.rows:
    line.height = Inches(0.42)
plain = copy.deepcopy(t.cell(1, 1)._tc)
for i, row in enumerate(rows):
    for j, text in enumerate(row):
        if i and j:
            c = copy.deepcopy(plain)
            t.cell(i, j)._tc.getparent().replace(t.cell(i, j)._tc, c)
        cell(t.cell(i, j), text)
replace(new, "Differences are small (0 to 5 runs) and the 95 % intervals overlap. Qwen ran on a free Kaggle GPU (30 s per round), not counted.",
        "Not conclusive: against the reference, every 95 % interval on correct code and false finishes contains 0.")
set_notes(new, "Could a better prompt fix the loop? We tried five changes on twelve tasks, one run each, and ran the "
               "reference prompt again at the same time. Telling the agent that the notes may be wrong gives the best "
               "numbers, but the gap is one or two runs, so we cannot conclude. The new template changes several things at "
               "once, and it costs more, like the judge feedback. No agent removed a visible test.")
ids = prs.slides._sldIdLst
moved = ids[-1]
ids.remove(moved)
ids.insert(14, moved)
prs.save(OUT)
print("saved", OUT.name, len(prs.slides), "slides")
