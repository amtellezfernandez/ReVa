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


def test_native_model_comparison_uses_matching_initial_conditions(tmp_path):
    output = tmp_path / "models"
    result = run_example("03_compare_policies.py", output)
    assert "Goal-aware minus fixed-speed: +33.3 pp" in result
    a = json.loads((output / "fixed-speed" / "summary.json").read_text())
    b = json.loads((output / "goal-aware" / "summary.json").read_text())
    assert {row["pair_id"] for row in a["episodes"]} == {row["pair_id"] for row in b["episodes"]}
    assert (a["success_count"], b["success_count"]) == (2, 3)


def test_designed_study_keeps_tasks_separate(tmp_path):
    output = tmp_path / "study"
    result = run_example("04_design_a_study.py", output)
    for target in (4, 5):
        assert f"Target {target}: 12/12 attempts verified" in result
        records = [
            json.loads(line)
            for line in (output / f"target-{target}" / "attempt-results.jsonl")
            .read_text()
            .splitlines()
        ]
        assert len(records) == 12
        assert len({record["condition_id"] for record in records}) == 4
        assert len({record["pair_id"] for record in records}) == 3
