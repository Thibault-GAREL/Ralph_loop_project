# 🔁 Can we trust the end of a Ralph loop?

![Python](https://img.shields.io/badge/python-3.12-blue.svg)
![MLflow](https://img.shields.io/badge/MLflow-3.15-0194E2.svg)
![Claude Code](https://img.shields.io/badge/agent-Claude%20Code%20Haiku-D97757.svg)
![Qwen](https://img.shields.io/badge/judge-Qwen3.5--9B-7C3AED.svg)

![License](https://img.shields.io/badge/license-MIT-green.svg)
![Contributions](https://img.shields.io/badge/contributions-welcome-orange.svg)

---

## 📝 Project Description
A **Ralph loop** calls a coding agent again and again on the same task, with a fresh context each time, until something says "done". This project asks which **stopping rule** gives a finish you can trust, and at what cost.
The agent (**Claude Code Haiku**) runs on a **Raspberry Pi**, the loop always goes to a fixed cap, and every rule is replayed offline on the same trajectory. Rules compared: the agent's own promise, visible tests, hidden tests, an LLM judge of the same model, a cross-family judge (**Qwen3.5-9B** on Kaggle), a combination, and "tests pass twice".
Hidden scoring tests, checked against mutants, decide if a finish is real.

---

## 🗺️ How it works

![Ralph loop](presentation/figures/fig_ralph_loop.svg)

Each iteration is one fresh agent call. Only the files and a short handoff survive. The PC scores every iteration afterwards, so all rules see exactly the same run.

---

## 📂 Repository structure

<details>
<summary>📂 <b>Show the file tree</b></summary>

```bash
├── src/                 # rules, scoring, judges, task builder
│   ├── raspberry/       # loop runner (ralph.py) and the scripts that push to and pull from the Pi
│   └── kaggle/          # Kaggle tool, kernel metadata, prompts shipped to the judge
├── data/tasks/          # the benchmark tasks (prompt, workspace, hidden and scoring tests, mutants)
├── tests/               # unit tests
├── data/annotation/     # blind human rating sheets
├── outputs/             # runs pulled from the Pi, logs, results
├── mlruns/              # MLflow store
├── paper/               # LaTeX report
├── presentation/        # oral deck and its build script
├── docs/                # state of the art, verification log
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

python -m src.check_tasks   # every reference passes, every mutant fails
python -m src.evaluate      # score and replay the rules on the runs in outputs/runs
python -m src.summarize     # one MLflow summary run, then: mlflow ui
python -m src.compare_conditions   # prompt conditions against the reference (docs/phase2_plan.md)
```

---

## 📖 Inspiration / Sources
This project is based on:
- [Ralph Wiggum as a "software engineer"](https://ghuntley.com/ralph/) (blog post, Geoffrey Huntley)
- [Done, But Still Working: Anytime Evaluation of When Coding Agents Should Stop](https://arxiv.org/abs/2611.22901) (paper)

Group project with Antoine GOUDEDRANCHE for the NLP and LLM course (IP Paris, M2).

Code created by me 😎, Thibault GAREL - [Github](https://github.com/Thibault-GAREL)
