"""Build the folder to hand in: the code archive (supplementary material) and the report.

    python -m src.make_submission        # writes submission/ (ignored by git)

The archive is a selection, nothing is deleted from the repository. It holds what is needed to read
the code, replay every rule, and score every version again. Left out: the MLflow store, the journals,
the older result folders, the first pilot, the prompts shipped to Kaggle and the earlier scores kept
before each correction. All of them stay in the GitHub repository.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import zipfile

from src.config import ROOT

OUT = ROOT / "submission"
NAME = "group26_ralph_loop_code"
KEEP = re.compile(r"""^(
    README\.md | LICENSE | requirements\.txt
  | src/(?!kaggle/shipped/).+
  | tests/test_.+\.py
  | data/.+
  | docs/(verification_log|phase2_plan|phase3_results|phase3_transcripts|etat_de_l_art)\.md
  | outputs/runs/(?!t0\d_)[^/]+/(?!.*before_).+
  | outputs/results/scoring_audit_2026-12-26/.+
  | outputs/results/(conditions_run-0[34]|check_tasks_2026-12-26|ratings_run-02).*
  | paper/(make_data\.py|data/.+)
  | presentation/figures/.+\.svg
)$""", re.X)


def main() -> None:
    listed = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=ROOT, capture_output=True,
                            check=True).stdout.decode("utf-8").split("\0")
    files = sorted({f for f in listed if KEEP.match(f) and (ROOT / f).is_file()})
    OUT.mkdir(exist_ok=True)
    target = OUT / f"{NAME}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in files:
            archive.write(ROOT / name, f"{NAME}/{name}")
    print(f"{target.relative_to(ROOT)}: {len(files)} files, {target.stat().st_size / 1e6:.1f} MB")
    report = ROOT / "paper" / "main.pdf"
    if report.exists():
        shutil.copy2(report, OUT / "group26_report.pdf")
        print("submission/group26_report.pdf copied from paper/main.pdf")
    todo = [p.name for p in (ROOT / "paper" / "sections").glob("*.tex") if r"\todo{" in p.read_text(encoding="utf-8")]
    if todo:
        print(f"WARNING: the report still has text to check by the group (in red) in {todo}")


if __name__ == "__main__":
    main()
