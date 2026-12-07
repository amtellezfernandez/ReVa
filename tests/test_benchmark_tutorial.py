import json
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("gymnasium")
ROOT = Path(__file__).resolve().parents[1]


def test_native_benchmark_tutorial_preserves_success_and_return(tmp_path):
    output = tmp_path / "benchmark"
    result = subprocess.run(
        [sys.executable, str(ROOT / "examples/05_use_a_benchmark.py"), "--output", str(output)],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    assert "Native and ReVa outcomes, step counts and returns agree" in result.stdout
    report = json.loads((output / "benchmark.json").read_text())
    a = report["policies"]["always-right"]
    b = report["policies"]["build-momentum"]
    assert [row["seed"] for row in a] == [row["seed"] for row in b] == [42, 43, 44]
    assert all(
        not row["success"] and row["steps"] == 200 and row["native_return"] == -200 for row in a
    )
    assert all(row["success"] and row["native_return"] == -row["steps"] for row in b)
