import os
import pathlib
import re
import shutil
import subprocess
import sys

import pytest

import nwb_benchmarks
from nwb_benchmarks.setup import load_dotenv_file

EXAMPLE_FILE_PATH = pathlib.Path(__file__).parent.parent / ".env.example"
VARIABLE_NAMES = {
    "NWB_BENCHMARKS_NETWORK_INTERFACE",
    "RUN_DOWNLOAD_BENCHMARKS",
    "RUN_INCREMENTAL_SLICING_BENCHMARKS",
    "TSHARK_PATH",
}


@pytest.fixture
def load(monkeypatch, tmp_path):
    """Load a `.env` file with the given text, and return what an environment with the given variables then holds."""

    def _load(text: str | None, **environment: str) -> dict[str, str]:
        file_path = tmp_path / ".env"
        if text is not None:
            file_path.write_text(text, encoding="utf-8")
        with monkeypatch.context() as patch:
            patch.setattr(os, "environ", environment)
            load_dotenv_file(file_path=file_path)
        return environment

    return _load


def test_variables_of_the_file_are_set(load):
    text = "# A comment\nNWB_BENCHMARKS_NETWORK_INTERFACE=en0\nRUN_INCREMENTAL_SLICING_BENCHMARKS=icephys,ophys\n"
    assert load(text, OTHER="kept") == {
        "NWB_BENCHMARKS_NETWORK_INTERFACE": "en0",
        "RUN_INCREMENTAL_SLICING_BENCHMARKS": "icephys,ophys",
        "OTHER": "kept",
    }


@pytest.mark.parametrize("value", ["/usr/bin/tshark", ""])
def test_a_variable_that_is_already_set_wins_even_when_empty(load, value):
    assert load("TSHARK_PATH=/from/the/file\n", TSHARK_PATH=value) == {"TSHARK_PATH": value}


@pytest.mark.parametrize("line", ["TSHARK_PATH=", "TSHARK_PATH=''", "TSHARK_PATH"])
def test_an_empty_value_in_the_file_counts_as_not_set(load, line):
    assert load(f"{line}\n") == {}


def test_a_missing_file_changes_nothing(load):
    assert load(None, OTHER="kept") == {"OTHER": "kept"}


def test_the_unchanged_example_file_sets_nothing(load):
    assert load(EXAMPLE_FILE_PATH.read_text(encoding="utf-8")) == {}


def test_the_uncommented_example_file_sets_every_variable(load):
    text = re.sub(r"^# (?=[A-Z_]+=)", "", EXAMPLE_FILE_PATH.read_text(encoding="utf-8"), flags=re.MULTILINE)
    environment = load(text)
    assert set(environment) == VARIABLE_NAMES
    # The backslashes of a Windows path survive in single quotes.
    assert environment["TSHARK_PATH"] == r"C:\Program Files\Wireshark\tshark.exe"


def test_importing_the_package_loads_the_file_at_the_root_of_its_clone(tmp_path):
    shutil.copytree(src=pathlib.Path(nwb_benchmarks.__file__).parent, dst=tmp_path / "src" / "nwb_benchmarks")
    (tmp_path / ".env").write_text("NWB_BENCHMARKS_NETWORK_INTERFACE=en0\n", encoding="utf-8")
    environment = {name: value for name, value in os.environ.items() if name not in VARIABLE_NAMES}
    output = subprocess.check_output(
        [sys.executable, "-c", "import nwb_benchmarks; print(nwb_benchmarks.NETWORK_INTERFACE)"],
        env={**environment, "PYTHONPATH": str(tmp_path / "src")},
        text=True,
    )
    assert output.splitlines()[-1] == "en0"
