import pathlib
import subprocess

import pytest

from nwb_benchmarks.command_line_interface import update_results_repo


def _git(*args: str, cwd: pathlib.Path) -> None:
    subprocess.run(
        ["git", "-c", "user.name=test", "-c", "user.email=test@example.com", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
    )


def test_update_results_repo_removes_results_deleted_upstream(tmp_path: pathlib.Path):
    upstream = tmp_path / "upstream"
    upstream.mkdir()
    _git("init", "-q", "-b", "main", cwd=upstream)
    (upstream / "stale.json").write_text("{}")
    _git("add", ".", cwd=upstream)
    _git("commit", "-q", "-m", "add", cwd=upstream)
    _git("clone", "-q", str(upstream), "clone", cwd=tmp_path)
    clone = tmp_path / "clone"

    _git("rm", "-q", "stale.json", cwd=upstream)
    _git("commit", "-q", "-m", "remove", cwd=upstream)
    update_results_repo(clone)

    assert (clone / "stale.json").exists() is False


def test_update_results_repo_warns_and_keeps_the_clone_when_the_pull_fails(tmp_path: pathlib.Path):
    (tmp_path / "result.json").write_text("{}")

    with pytest.warns(UserWarning, match="Could not update the results repository"):
        update_results_repo(tmp_path)

    assert (tmp_path / "result.json").exists() is True
