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
    TASKS_DIR: Path = ROOT / "tasks"
    RUNS_DIR: Path = ROOT / "outputs" / "runs"

    # Agent (runs on the Raspberry Pi through Claude Code headless)
    AGENT_MODEL: str = "haiku"
    MAX_ITERATIONS: int = 6           # fixed cap, every run goes to the end (offline replay)
    HANDOFF_MAX_CHARS: int = 500      # summary passed from one iteration to the next
    ITERATION_TIMEOUT_S: int = 900    # one claude -p call
    REPETITIONS: int = 3              # runs per task, the agent is not deterministic

    # Scoring (runs on the PC, never on the Pi)
    TEST_TIMEOUT_S: int = 120

    # Judge from another model family (Ollama for the pilot, Kaggle for the full run)
    JUDGE_BACKEND: str = "ollama"
    JUDGE_MODEL: str = "qwen3.5:4b-q4_K_M"
    OLLAMA_URL: str = "http://localhost:11434"

    # Stopping rules replayed on every run. "combination" requires every listed signal.
    RULES: list[str] = ["self", "visible", "hidden", "judge", "combination", "twice"]
    COMBINATION: list[str] = ["visible", "hidden", "judge"]

    # Pi layout (relative to the pi user's home)
    PI_ROOT: str = "ralph"


config = Config()
