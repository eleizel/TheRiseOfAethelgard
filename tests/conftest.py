import os
from pathlib import Path


def pytest_configure(config):
    """Ensure tests always run with the repository root as working directory."""
    repo_root = Path(__file__).resolve().parent.parent
    if Path.cwd().resolve() != repo_root:
        os.chdir(repo_root)
