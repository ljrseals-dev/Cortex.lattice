"""Optional, explicit delegation to the separately installed 100-trees CLI."""

from __future__ import annotations

import shutil
import subprocess
from collections.abc import Sequence


class CTreeUnavailableError(RuntimeError):
    """Raised when the optional ctree executable is not installed."""


def run_ctree(arguments: Sequence[str]) -> int:
    """Run ctree with an argument vector; never invoke a shell or run implicitly."""
    if not arguments:
        raise ValueError("a ctree subcommand is required")
    executable = shutil.which("ctree")
    if executable is None:
        raise CTreeUnavailableError(
            "ctree is not installed; install with "
            "'python -m pip install -e ".[orchestration]'."
        )
    completed = subprocess.run([executable, *arguments], check=False)
    return completed.returncode
