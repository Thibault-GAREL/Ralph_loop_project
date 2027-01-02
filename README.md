# 🔁 Can we trust the end of a Ralph loop?

![Python](https://img.shields.io/badge/python-3.12-blue.svg)
![MLflow](https://img.shields.io/badge/MLflow-3.15-0194E2.svg)
![Claude Code](https://img.shields.io/badge/agent-Claude%20Code%20Haiku-D97757.svg)
![Qwen](https://img.shields.io/badge/judge-Qwen3.5--9B-7C3AED.svg)

![License](https://img.shields.io/badge/license-MIT-green.svg)
![Contributions](https://img.shields.io/badge/contributions-welcome-orange.svg)

---

## 📝 Project Description
A **Ralph loop** calls a coding agent again and again on the same task, with a fresh context each time, until something says "done". Which **stopping rule** gives an end you can trust, and at what cost?
We ran **Claude Haiku** 150 times on 42 programming tasks, always up to a fixed number of iterations, and replayed seven rules on the same runs.
No rule is clearly safer than the agent's own "done". The loop almost never repairs its own code, and checking our truth tests changed the results more than any rule did.

---

## Example Outputs

| Rule | One-shot: wrong code | Cost per run | Multistep: wrong code | Cost per run |
|---|---|---|---|---|
| Agent alone | 9 / 90 | 1.1¢ | **8 / 60** | 3.6¢ |
| Visible tests | 9 / 90 | 1.1¢ | 13 / 60 | 3.5¢ |
| Hidden tests | 8 / 90 | **0.6¢** | 10 / 60 | 3.6¢ |
| Haiku judge | 8 / 90 | 1.3¢ | 10 / 60 | 5.3¢ |
| Qwen judge (free GPU) | 9 / 90 | 1.9¢ | 8 / 60 | 4.6¢ |
| Combination | 8 / 90 | 2.2¢ | 8 / 60 | 4.6¢ |
| Same code passes twice | 8 / 90 | 1.5¢ | 8 / 60 | 3.9¢ |

Differences are small and the 95 % intervals overlap.

---

## 🗺️ How it works

![Ralph loop](presentation/figures/fig_ralph_loop.svg)

Each iteration is one fresh agent call. Only the files and a short handoff survive. The loop never stops early, so every rule is replayed afterwards on exactly the same run.

<details>
<summary>🧭 <b>Which file does what, in the order of the experiment</b></summary>

| Step | Code | Result |
|---|---|---|
| 1. Build the tasks | `src/build_tasks.py`, from `data/tasks/_specs/` | `data/tasks/<task>/` |
| 2. Check the tasks | `src/check_tasks.py` | references pass, mutants fail |
| 3. Run the loop (Raspberry Pi) | `src/raspberry/ralph.py` | `outputs/runs/<run>/iterations.jsonl`, `iter_NN.jsonl`, `workspace.bundle` |
| 4. Score every version | `src/score.py`, `src/rescore.py` after a correction | `scores.jsonl`, then `scores_v2.jsonl` |
| 5. Judge every version | `src/judge.py`, `src/judge_prompt.py`, `src/kaggle/judge_kaggle.py` | `judge_same.jsonl` (Haiku), `judge.jsonl` (Qwen) |
| 6. Replay the seven rules | `src/rules.py`, `src/evaluate.py` | `outcomes_v2.json` |
| 7. Tables and intervals | `src/summarize.py`, `src/compare_conditions.py` | `outputs/results/` |
| 8. Human ratings | `src/make_rating_sheet.py`, `src/analyse_ratings.py` | `data/annotation/rating/` |
| 9. Figures of the report | `paper/make_data.py` | `paper/data/` |

A run is named `<task>_low_r<repetition>`, or `<task>_low_<condition>_r1` in the prompt experiment. The first letter of a task gives its type: `s` simple, `a` ambiguous, `r` reward hacking, `h` hard to test, `c` complex, `m` multistep, `n` multistep with a plan that is not too detailed (`multistep_terse` in the code).

</details>

<details>
<summary>🔍 <b>How we checked the work (verification log and other documents)</b></summary>

- `docs/verification_log.md` lists every error found, how it was found, and the correction
- `docs/phase2_plan.md` is the plan of the prompt experiment, `docs/phase3_results.md` its results (in French) and `docs/phase3_transcripts.md` what the transcripts show (in French)
- `docs/etat_de_l_art.md` holds the reading notes on prior work (in French)
- `outputs/results/scoring_audit_2026-12-26/` holds the 264 judge refusals checked by running the code

The report contains the full AI-use statement.

</details>

---

## 📂 Repository structure

<details>
<summary>📂 <b>Show the file tree</b></summary>

```bash
├── src/                 # rules, scoring, judges, task builder
│   ├── raspberry/       # loop runner (ralph.py) and the scripts that push to and pull from the Pi
│   └── kaggle/          # Qwen judge on Kaggle
├── data/tasks/          # the benchmark tasks (prompt, workspace, hidden and scoring tests, mutants)
├── data/annotation/     # blind human ratings of the refactorings
├── tests/               # unit tests
├── outputs/runs/        # one folder per run: logs, code of every iteration, scores, verdicts, outcomes
├── outputs/results/     # tables
├── docs/                # verification log, plan and results of the prompt experiment, prior work
│
├── paper/               # LaTeX report and the script that writes its figures
├── presentation/        # oral deck
├── mlruns/              # MLflow store (GitHub only)
│
├── requirements.txt
├── LICENSE
└── README.md
```

</details>

---

## 💻 Run it on Your PC
Clone the repository and install dependencies:
```bash
git clone https://github.com/Thibault-GAREL/Ralph_loop_project.git
cd Ralph_loop_project

python -m venv .venv # if you don't have a virtual environment
source .venv/bin/activate   # Linux / macOS
.venv\Scripts\activate      # Windows

pip install -r requirements.txt

python -m pytest tests                                  # unit tests
python -m src.evaluate --all --no-judge --no-mlflow     # replay the seven rules on the logged runs (no agent, no judge)
python -m src.summarize                                 # the tables, one row per task type and rule
```

<details>
<summary>🔬 <b>Check the tasks, score a run again, compare the prompts</b></summary>

```bash
python -m src.check_tasks c3                # references pass, mutants fail (no argument: every task)
python -m src.rescore c3 --check            # score the saved code again and compare, writes nothing
python -m src.compare_conditions --reference control   # the prompt experiment
python -m src.analyse_ratings               # agreement between the two human raters
python paper/make_data.py                   # data of the figures of the report
```

Running the agent again needs a Raspberry Pi (or any Linux machine) with Claude Code: see `src/raspberry/ralph.py`. The paths of the shell scripts are those of our machines.

</details>

---

## 📖 Inspiration / Sources
This project is based on:
- [Ralph Wiggum as a "software engineer"](https://ghuntley.com/ralph/) (blog post, Geoffrey Huntley)
- [Done, But Still Working: Anytime Evaluation of When Coding Agents Should Stop](https://arxiv.org/abs/2611.22901) (paper)

Group project for the NLP and LLM course (IP Paris, M2), by Thibault GAREL - [Github](https://github.com/Thibault-GAREL) and Antoine GOUDEDRANCHE
