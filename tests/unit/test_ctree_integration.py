from __future__ import annotations

from unittest.mock import Mock

import pytest

from cortex_lattice.integrations import ctree


def test_requires_a_subcommand() -> None:
    with pytest.raises(ValueError, match="subcommand"):
        ctree.run_ctree([])


def test_reports_missing_optional_executable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ctree.shutil, "which", lambda _: None)
    with pytest.raises(ctree.CTreeUnavailableError, match="not installed"):
        ctree.run_ctree(["route", "inspect this model"])


def test_forwards_arguments_without_shell(monkeypatch: pytest.MonkeyPatch) -> None:
    runner = Mock(return_value=Mock(returncode=7))
    monkeypatch.setattr(ctree.shutil, "which", lambda _: "/usr/bin/ctree")
    monkeypatch.setattr(ctree.subprocess, "run", runner)

    result = ctree.run_ctree(["route", "review", "this bundle"])

    assert result == 7
    runner.assert_called_once_with(
        ["/usr/bin/ctree", "route", "review", "this bundle"],
        check=False,
    )
