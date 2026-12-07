from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_documented_python_commands_use_uv() -> None:
    paths = [
        ROOT / "README.md",
        *sorted((ROOT / "docs").glob("*.md")),
        ROOT / "examples/README.md",
        *sorted((ROOT / "examples").rglob("*/README.md")),
        *sorted((ROOT / "scripts").glob("*.sh")),
    ]
    failures: list[str] = []
    for path in paths:
        for line_number, line in enumerate(path.read_text().splitlines(), start=1):
            command = line.strip()
            if command.startswith(("python ", "python3 ", "PYTHONPATH=src python ")):
                failures.append(f"{path.relative_to(ROOT)}:{line_number}: {command}")
            if "pip install" in command or "python -m pip" in command:
                failures.append(f"{path.relative_to(ROOT)}:{line_number}: {command}")
            requires_lock = path.suffix == ".sh" or path.name == "cluster-execution.md"
            if requires_lock and command.startswith("uv run ") and "--locked" not in command:
                failures.append(f"{path.relative_to(ROOT)}:{line_number}: {command}")
            if requires_lock and command.startswith("uv sync ") and "--locked" not in command:
                failures.append(f"{path.relative_to(ROOT)}:{line_number}: {command}")

    assert not failures, "commands must use uv (locked for scripts and cluster runs):\n" + "\n".join(failures)
