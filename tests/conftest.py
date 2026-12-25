"""Shared test setup. The `record` helper checks a result and also writes it
to outputs/experiment_logs/test_report.md with the actual value."""

import sys
from importlib.metadata import version
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
_rows = []


@pytest.fixture
def record():
    def _record(objective, given, expected, actual, passed):
        _rows.append((objective, given, expected, actual,
                      "PASS" if passed else "FAIL"))
        assert passed, f"{objective}: expected {expected}, got {actual}"
    return _record


def pytest_sessionfinish(session, exitstatus):
    if not _rows:
        return
    lines = ["# Test report", "",
             "This file is written automatically by `python -m pytest`. "
             "The actual values come from the last run.", "",
             f"Qiskit {version('qiskit')}, Aer {version('qiskit-aer')}", "",
             "| # | Test objective | Input | Expected | Actual | Status |",
             "|---|---|---|---|---|---|"]
    for i, row in enumerate(_rows, 1):
        cells = [str(c).replace("|", "\\|") for c in row]
        lines.append(f"| {i} | " + " | ".join(cells) + " |")
    path = ROOT / "outputs" / "experiment_logs" / "test_report.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
