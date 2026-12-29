import json
import pathlib
import sys

import pytest

from nwb_benchmarks.command_line_interface import main
from nwb_benchmarks.database import validate_record
from nwb_benchmarks.setup._configure_machine import get_machine_file_checksum
from nwb_benchmarks.utils import get_dictionary_checksum

MACHINE = {"name": "test", "version": "1.4.1", "os": {}}
ENVIRONMENT = {"3.12": [{"name": "pynwb", "version": "3.1.0", "build": "py_0", "channel": "conda-forge"}]}
MACHINE_ID = get_machine_file_checksum(MACHINE)
ENVIRONMENT_ID = get_dictionary_checksum(ENVIRONMENT)
RESULTS = {
    "database_version": "5.0.0",
    "timestamp": "2026-12-29-12-00-00",
    "commit_hash": "abcdef0",
    "environment_id": ENVIRONMENT_ID,
    "machine_id": MACHINE_ID,
    "results": {"bench.Timed.time_read": {"{'name': 'A', 'https_url': 'https://example.invalid'}": [1.0, 2.0]}},
}


@pytest.fixture
def write(tmp_path):
    """Return a function that writes a record, in a repository that holds one valid machine and environment."""

    def _write(path: str, content: dict) -> pathlib.Path:
        file_path = tmp_path / path
        file_path.parent.mkdir(exist_ok=True)
        file_path.write_text(json.dumps(content))
        return file_path

    _write(f"machines/machine-{MACHINE_ID}.json", MACHINE)
    _write(f"environments/environment-{ENVIRONMENT_ID}.json", ENVIRONMENT)
    return _write


def test_valid_records(write, tmp_path):
    write("results/new.json", RESULTS)
    file_paths = list(tmp_path.rglob("*.json"))
    assert len(file_paths) == 3
    for file_path in file_paths:
        validate_record(file_path=file_path)


def test_renamed_machine_keeps_its_file_name(write):
    validate_record(file_path=write(f"machines/machine-{MACHINE_ID}.json", {**MACHINE, "name": "other"}))


NO_PYNWB = {"3.12": [{"name": "numpy", "version": "2.0.0", "build": "py_0"}]}


@pytest.mark.parametrize(
    "path, content, message",
    [
        ("other/new.json", RESULTS, "is not in one of the folders"),
        ("results/new.json", {**RESULTS, "database_version": "0.9.0"}, "is skipped by the analysis"),
        ("results/new.json", {**RESULTS, "results": {}}, "holds no results"),
        ("results/new.json", {**RESULTS, "machine_id": "0" * 40}, "refers to machines/machine-0+.json"),
        ("results/new.json", {**RESULTS, "environment_id": "0" * 40}, "refers to environments/environment-0+.json"),
        ("machines/machine-0.json", MACHINE, f"should be named machine-{MACHINE_ID}.json"),
        ("environments/environment-0.json", ENVIRONMENT, f"should be named environment-{ENVIRONMENT_ID}.json"),
        (f"environments/environment-{get_dictionary_checksum(NO_PYNWB)}.json", NO_PYNWB, "does not list pynwb"),
    ],
)
def test_broken_records(write, path, content, message):
    with pytest.raises(ValueError, match=message):
        validate_record(file_path=write(path, content))


def test_missing_key(write):
    content = {key: value for key, value in RESULTS.items() if key != "commit_hash"}
    with pytest.raises(KeyError, match="commit_hash"):
        validate_record(file_path=write("results/new.json", content))


def test_mixed_value_types(write):
    with pytest.raises(TypeError):
        validate_record(file_path=write("results/new.json", {**RESULTS, "results": {"bench": {"{}": [1.0, "x"]}}}))


def test_command(write, tmp_path, monkeypatch, capsys):
    write("results/good.json", RESULTS)
    (tmp_path / "results" / "bad.json").write_text("{")
    monkeypatch.chdir(tmp_path / "results")

    monkeypatch.setattr(sys, "argv", ["nwb_benchmarks", "validate", "good.json"])
    main()
    assert capsys.readouterr().out == "ok: good.json\n"

    monkeypatch.setattr(sys, "argv", ["nwb_benchmarks", "validate", "bad.json", "good.json"])
    with pytest.raises(SystemExit) as exit_info:
        main()
    assert exit_info.value.code == 1
    output = capsys.readouterr().out
    assert "FAILED: bad.json: JSONDecodeError" in output
    assert "ok: good.json" in output
