"""All experiment settings in one place.

The Raspberry Pi side (ralph.py) only uses the standard library, so it receives
its settings as command line arguments built from this file by the scripts.
"""

from pathlib import Path

from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[1]


class Config(BaseModel):
    # Experiment
    EXPERIMENT: str = "ralph-stop-rules"
    TASKS_DIR: Path = ROOT / "data" / "tasks"
    RUNS_DIR: Path = ROOT / "outputs" / "runs"

    # Agent (runs on the Raspberry Pi through Claude Code headless)
    AGENT_MODEL: str = "haiku"
    AGENT_EFFORT: str = "low"         # the pilot at default effort solved 4 of 5 tasks at iteration 1
    MAX_ITERATIONS: int = 8           # one-shot tasks. Multistep: 10 (m1 to m6) or 12 (m7 to m9, n7 to n9)
    HANDOFF_MAX_CHARS: int = 500      # summary passed from one iteration to the next
    ITERATION_TIMEOUT_S: int = 900    # one claude -p call
    REPETITIONS: int = 3              # one-shot tasks, the agent is not deterministic. Multistep: 5

    # Scoring (runs on the PC, never on the Pi)
    TEST_TIMEOUT_S: int = 120
    # Second version of the scoring (2026-12-26). The first files, scores.jsonl and outcomes.json, stay untouched.
    SCORES_FILE: str = "scores_v2.jsonl"
    OUTCOMES_FILE: str = "outcomes_v2.json"

    # Two judges see the same prompt (task, original visible tests, sources, test diff):
    #   judge      : another model family, Qwen3.5-9B in fp16 on Kaggle's two free T4 GPUs
    #   judge_same : the agent's own model, Haiku at low effort, run on the Pi (clean Claude Code)
    JUDGE_MODEL: str = "Qwen/Qwen3.5-9B"
    SAME_JUDGE_MODEL: str = "haiku"
    SAME_JUDGE_EFFORT: str = "low"
    GIT_BASH: str = r"C:\Program Files\Git\bin\bash.exe"
    PI_SCRIPT: str = "/c/Users/garel/.claude/skills/thibault-raspberry/scripts/pi.sh"

    # Stopping rules replayed on every run. "combination" requires every listed signal.
    RULES: list[str] = ["self", "visible", "hidden", "judge", "judge_same", "combination", "twice"]
    COMBINATION: list[str] = ["visible", "hidden", "judge"]

    # Pi layout (relative to the pi user's home)
    PI_ROOT: str = "ralph"


config = Config()
