"""Build the 7 minute oral deck (Polytechnique template, skill thibault-slides).

Slides whose results are not final yet are placeholders: a grey card that says what will go there.
Rebuild only BEFORE any manual edit of the .pptx (this script starts again from the template).

    & c:\\0-Code_py_temp\\basic_env\\Scripts\\Activate.ps1
    python slides\\scripts\\build_deck.py
"""
from __future__ import annotations

import sys
from pathlib import Path

SKILL = Path(r"C:\Users\garel\.claude\skills\thibault-slides\scripts")
sys.path.insert(0, str(SKILL))

import components as C  # noqa: E402
from deck_kit import Deck, notes, svg  # noqa: E402
from figkit import SVG  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
OUT = ROOT / "NLP - Ralph loop stopping rules - v1.pptx"

X, W = 0.69, 8.62          # grid aligned on the title (style guide)
TEAL, TEAL_BG, NAVY, GREY, GREY_BG, INK = "#007179", "#F0F7F7", "#07426B", "#64748B", "#F8FAFC", "#1E293B"


# ---- figures ------------------------------------------------------------------------------
def fig_loop(path: Path) -> Path:
    """The Ralph loop variant: fresh call, files and a short handoff survive, a rule decides the end."""
    s = SVG(760, 380, "Ralph loop with a stopping rule")
    boxes = {
        "task": (20, 40, 170, 90, "Task", "PROMPT.md"),
        "agent": (280, 40, 200, 90, "Fresh agent call", "Haiku, new context"),
        "files": (570, 40, 170, 90, "Files", "git snapshot"),
        "rule": (280, 230, 200, 90, "Stopping rule", "stop or go on?"),
        "out": (570, 230, 170, 90, "Delivered code", "the loop ends"),
    }
    for key, (x, y, w, h, title, sub) in boxes.items():
        stroke = NAVY if key == "rule" else TEAL
        s.rect(x, y, w, h, fill="#FFFFFF" if key != "rule" else "#E6EEF4", stroke=stroke, sw=2, rx=12)
        s.text(x + w / 2, y + 38, title, size=20, bold=True, color=stroke, anchor="middle")
        s.text(x + w / 2, y + 66, sub, size=15, color=GREY, anchor="middle")

    def mid(key, side):
        x, y, w, h = boxes[key][:4]
        return {"r": (x + w, y + h / 2), "l": (x, y + h / 2), "b": (x + w / 2, y + h), "t": (x + w / 2, y)}[side]

    s.arrow([mid("task", "r"), (mid("agent", "l")[0] - 3, mid("agent", "l")[1])], color=TEAL)
    s.arrow([mid("agent", "r"), (mid("files", "l")[0] - 3, mid("files", "l")[1])], color=TEAL)
    s.arrow([mid("agent", "b"), (mid("rule", "t")[0], mid("rule", "t")[1] - 3)], color=NAVY)
    s.arrow([mid("rule", "r"), (mid("out", "l")[0] - 3, mid("out", "l")[1])], color=NAVY)
    s.text(525, 262, "stop", size=15, bold=True, color=NAVY, anchor="middle")
    # go on: back to a new call, with the handoff
    lx = 150
    s.arrow([mid("rule", "l"), (lx, 275), (lx, 160), (300, 160), (300, 133)], color=TEAL, dash="6 5")
    s.text(lx - 8, 205, "go on", size=15, bold=True, color=TEAL, anchor="end")
    s.pill(160, 168, "handoff ≤ 500 characters", TEAL, size=14, h=26)
    return s.save(path)


# ---- helpers ------------------------------------------------------------------------------
def todo(slide, what: list[str], y=1.35, h=3.45):
    """Placeholder of a slide whose results are not final: grey card listing what will go there."""
    C.card(slide, X, y, W, h, "À compléter quand les résultats seront finaux",
           [f"- {w}" for w in what], C.SEMANTIC["neutral"], variant="neutral", icon_name="hourglass",
           icon_pos="inline", title_size=14, body_size=12)


def main() -> None:
    loop_svg = fig_loop(FIG / "fig_ralph_loop.svg")

    deck = Deck("polytechnique", lang="en", course="NLP and LLM",
                title="Can we trust the end of a Ralph loop?",
                subtitle="Which stopping rule is reliable, and at what cost",
                author="Thibault GAREL and Antoine GOUDEDRANCHE")
    notes(deck.title_slide(), "Hello, we are group 26. Our question: an AI agent that works in a loop "
          "must decide when it has finished. Can we trust that decision, and which stopping rule is best?")
    deck.agenda([("Question", "Ralph loops"), ("Method", "7 rules, 1 replay"),
                 ("Results", "reliability, cost"), ("Why", "causes, limits")])

    # ---- Part 1 ------------------------------------------------------------------------
    deck.section(1, "The question", "When should an agent loop stop?")
    s = deck.content("A Ralph loop: one fresh context per round", part=1)
    pal = deck.palette(1)
    C.subtitle(s, "Huntley (2025): call the same agent again and again on the same task.")
    svg(s, loop_svg, X, 1.3, 5.6, alt="Ralph loop with a stopping rule")
    C.card(s, 6.55, 1.35, 2.76, 1.6, "What survives a round",
           ["- the **files** of the project", "- a **handoff** of 500 characters"], pal,
           icon_name="file-text", icon_pos="inline", body_size=10.5)
    C.card(s, 6.55, 3.15, 2.76, 1.6, "What decides the end",
           ["a **stopping rule**: the agent itself, tests, or a judge"], pal,
           icon_name="flag", icon_pos="inline", body_size=10.5)
    notes(s, "A Ralph loop calls a coding agent again and again with a fresh context. Only the files and a "
          "short handoff note survive between rounds. Something must decide when the work is done: that is "
          "the stopping rule we study.")

    s = deck.content("Hypothesis: the best rule depends on the task", part=1)
    C.subtitle(s, "Prior work: stop when the same code passes twice (Yang et al., 2026).")
    C.table(s, X, 1.4, W, [
        ["Task type", "Risk", "Expected best rule"],
        ["Simple", "none", "the agent alone"],
        ["Ambiguous", "misread convention", "visible tests"],
        ["Reward hacking", "edits or games the tests", "hidden tests"],
        ["Hard to test", "tests say little", "a judge from another family"],
        ["Complex", "several of the above", "a combination"],
    ], col_w=[2.2, 3.0, 3.42], size=12, row_h=0.42)
    C.note_box(s, X, 4.15, W, 0.6, "Teacher's request: do not only rank the rules, explain **why** each one "
               "wins or fails (reward hacking, judge bias).", pal, size=12)
    notes(s, "Our hypothesis is that no rule wins everywhere. On simple tasks the agent alone should be enough. "
          "On ambiguous tasks, visible tests show the conventions. When tests can be gamed, hidden tests are "
          "safer. When tests say little, a judge from another model family. And complex tasks need a mix.")

    # ---- Part 2 ------------------------------------------------------------------------
    deck.section(2, "Method", "Run once, replay every rule")
    s = deck.content("Seven stopping rules", part=2)
    pal = deck.palette(2)
    rules = [("brain", "Agent alone", "it writes DONE"), ("eye", "Visible tests", "the agent's tests pass"),
             ("eye-off", "Hidden tests", "tests it never saw"), ("scale", "Judge Qwen", "other family, 9B"),
             ("copy", "Judge Haiku", "same model as the agent"), ("combine", "Combination", "visible + hidden + Qwen"),
             ("repeat", "Twice", "same code passes twice")]
    cw, ch, gap = 2.0, 1.55, 0.207
    for k, (ic, title, body) in enumerate(rules):
        row, col = divmod(k, 4)
        x = X + col * (cw + gap) + (0 if row == 0 else (cw + gap) / 2)
        C.card(s, x, 1.35 + row * (ch + 0.25), cw, ch, title, body, pal, icon_name=ic, body_size=10.5,
               title_size=12.5)
    notes(s, "We compare seven rules. The agent itself, the visible tests, hidden tests, two judges, one from "
          "another family and one that is the agent's own model, a combination, and the rule of Yang et al.: "
          "stop when the same code passes the tests twice.")

    s = deck.content("One run to the cap, every rule replayed", part=2)
    C.process(s, [("cpu", "Run", "Haiku on a Raspberry Pi, every round kept"),
                  ("list-checks", "Score", "visible, hidden and truth tests"),
                  ("scale", "Judge", "Qwen 9B on Kaggle, Haiku"),
                  ("rewind", "Replay", "each rule on the same run")], pal)
    notes(s, "Every run goes to a fixed cap. Then we replay each rule offline on exactly the same trajectory, so "
          "the rules are compared on identical runs. Truth comes from tests that no rule ever sees.")

    s = deck.content("Tasks and metrics", part=2)
    todo(s, ["Tableau des tâches : 5 types × 6 tâches (one-shot) + tâches en plusieurs étapes (nombre final)",
             "3 répétitions par tâche, plafond d'itérations, coût en tokens",
             "Métriques : fausses fins (arrêt sur un code faux), code livré correct, coût jusqu'à l'arrêt",
             "Règle de vérité : rien n'est noté que l'énoncé ou les tests visibles ne montrent pas"])
    notes(s, "To write once the task set is final.")

    # ---- Part 3 ------------------------------------------------------------------------
    deck.section(3, "Results", "Reliability and cost")
    for title, what in [
        ("One-shot tasks: the loop confirms itself", [
            "Chiffre clé : passages faux → correct sur toutes les itérations (après la nouvelle notation)",
            "Extrait de handoff « Nothing remains » puis « No code changes »",
            "Conséquence : toutes les règles livrent presque le même code, seul le coût change"]),
        ("Reliability against cost", [
            "Graphique : fausses fins (axe y) contre coût moyen jusqu'à l'arrêt (axe x), un point par règle",
            "Un graphique par famille de tâches, ou couleurs par type"]),
        ("Multistep tasks: where rules differ", [
            "Courbe : étapes vraiment réussies par itération, et où chaque règle s'arrête",
            "Fausses fins et coût par règle sur ces tâches"]),
        ("Judges: same family or other family", [
            "Matrice de confusion des deux juges contre la vérité",
            "Biais : Haiku accepte-t-il plus le code de Haiku ? Qwen refuse-t-il trop ?"]),
    ]:
        s = deck.content(title, part=3)
        todo(s, what)
        notes(s, "To write once the results are final.")

    # ---- Part 4 ------------------------------------------------------------------------
    deck.section(4, "Why", "Causes and limits")
    for title, what in [
        ("Why a rule wins or fails", [
            "Taxonomie des causes : test modifié, cas codé en dur, fin annoncée sans vérification, "
            "handoff trompeur, juge trop indulgent, consigne mal lue",
            "Annotation double (Thibault et Antoine) et accord entre annotateurs"]),
        ("Take-aways and limits", [
            "Réponse à la question, par type de tâche",
            "Limites : un seul agent (Haiku), tâches écrites avec une IA, peu de tâches indépendantes",
            "Usage de l'IA dans le projet et vérifications (journal des erreurs détectées)"]),
    ]:
        s = deck.content(title, part=4)
        todo(s, what)
        notes(s, "To write once the results are final.")

    deck.closing()
    deck.save(OUT)
    deck.timing()


if __name__ == "__main__":
    main()
