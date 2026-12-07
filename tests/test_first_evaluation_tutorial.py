"""Exercise the actual commands linked from the first-use documentation."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_example(script, output, *args):
    return subprocess.run(
        [sys.executable, str(ROOT / "examples" / script), "--output", str(output), *args],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout


def test_first_comparison_and_rerun_preserve_results(tmp_path):
    output = tmp_path / "first"
    run_example("01_first_evaluation.py", output)
    report = json.loads((output / "comparison.json").read_text())
    assert [row["model_calls"] for row in report] == [9, 5]
    assert report[1]["paired"]["matched_pairs"] == 3
    assert report[1]["paired"]["success_gap_b_minus_a"] == 0
    run_example("01_first_evaluation.py", output, "--episodes", "6")
    assert json.loads((output / "comparison.json").read_text()) == report
    (later,) = tmp_path.glob("first-*")
    assert json.loads((later / "comparison.json").read_text())[1]["paired"]["matched_pairs"] == 6


def test_same_experiment_can_be_frozen_and_resumed(tmp_path):
    output = tmp_path / "study"
    for _ in range(2):
        result = run_example("02_paired_study.py", output)
        assert "Recorded 6/6 planned attempts" in result
        assert "Saved files verified: True" in result
    assert len((output / "attempt-results.jsonl").read_text().splitlines()) == 6
