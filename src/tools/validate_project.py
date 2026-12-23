"""Continuous validation runner for lint, architecture boundaries, contracts, and full test suite."""

from __future__ import annotations

import subprocess
import sys
import time


def _run_stage(name: str, cmd: list[str]) -> bool:
    print(f"\n=== [{name}] {' '.join(cmd)} ===")
    t0 = time.perf_counter()
    proc = subprocess.run(cmd, check=False)
    elapsed = time.perf_counter() - t0
    status = "PASS" if proc.returncode == 0 else "FAIL"
    print(f"=== [{name}] {status} ({elapsed:.2f}s) ===")
    return proc.returncode == 0


def main() -> int:
    py = sys.executable
    stages = [
        ("Ruff Lint", [py, "-m", "ruff", "check", "src", "tests"]),
        (
            "Architecture & Contracts",
            [py, "-m", "pytest", "tests/test_architecture_boundary.py", "tests/test_refactor_phase4_contracts.py", "-q"],
        ),
        ("Full Pytest Suite", [py, "-m", "pytest", "-q"]),
    ]
    for name, cmd in stages:
        if not _run_stage(name, cmd):
            return 1
    print("\nAll validation stages passed!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
