import datetime

import pytest

pl = pytest.importorskip("polars")

from nwb_benchmarks.database import BenchmarkDatabase
from nwb_benchmarks.database._processing import (
    ENVIRONMENT_TIMEPOINTS,
    software_environment_ids,
)

DATED_ID = ENVIRONMENT_TIMEPOINTS["2026-10-07"]
REHASHED_ID = "e833ef393e1bef9cf9915915b1604a87c7b004dc"


def make_environment(environment_id: str, **packages: str) -> dict:
    defaults = dict(
        python="3.13.16 (h1)",
        pynwb="4.2.0 (pyh0)",
        hdmf="6.2.0 (pyh0)",
        aiohttp="3.14.4 (pypi_0)",
        numpy="2.3.5 (osx-arm64)",
    )
    return dict(
        environment_id=environment_id, preamble="3.13.16 | packaged by conda-forge | (main)", **{**defaults, **packages}
    )


ENVIRONMENTS = pl.DataFrame(
    [
        make_environment(REHASHED_ID),
        make_environment(DATED_ID),
        make_environment("linux", numpy="2.5.4 (linux-64)"),
        make_environment("newer-aiohttp-b", aiohttp="3.14.5 (pypi_0)"),
        make_environment("newer-aiohttp-a", aiohttp="3.14.5 (pypi_0)", numpy="2.5.4 (linux-64)"),
        make_environment("dev-hdmf", hdmf="6.2.0.dev3+g9a469cf (pypi_0)", aiohttp="3.14.5 (pypi_0)"),
        make_environment("older-python", python="3.11.7 (h2)"),
    ]
)


def make_row(*, environment_id: str, variable: str) -> dict:
    row = dict(
        uuid=variable,
        version="5.0.0",
        commit_hash="abc",
        environment_id=environment_id,
        machine_id="machine",
        timestamp=datetime.datetime(2026, 11, 6),
        benchmark_name="time_remote_slicing.HDF5PyNWBRos3ContinuousSliceBenchmark.time_slice",
        parameter_case_name="EcephysTestCase",
        parameter_case_slice_range=["slice(0, 80, None)"],
        value=1.0,
        variable=variable,
        value_index=0,
    )
    return row


def test_environments_with_the_same_tracked_packages_are_one_software_environment():
    mapping = software_environment_ids(ENVIRONMENTS)

    assert mapping == {
        REHASHED_ID: DATED_ID,
        DATED_ID: DATED_ID,
        "linux": DATED_ID,
        "newer-aiohttp-a": "dev-hdmf",
        "newer-aiohttp-b": "dev-hdmf",
        "dev-hdmf": "dev-hdmf",
        "older-python": "older-python",
    }


def test_results_are_relabeled_with_their_software_environment(tmp_path):
    ENVIRONMENTS.write_parquet(tmp_path / "environments.parquet")
    rows = [
        make_row(environment_id=REHASHED_ID, variable="a"),
        make_row(environment_id=DATED_ID, variable="b"),
        make_row(environment_id="linux", variable="c"),
        make_row(environment_id="newer-aiohttp-a", variable="d"),
        make_row(environment_id="no-environment-file", variable="e"),
    ]
    lazy_df = pl.DataFrame(rows).lazy()

    database = BenchmarkDatabase(db_directory=tmp_path, environment_ids=[DATED_ID])
    result = database._preprocess_results(lazy_df).collect()

    assert sorted(result["variable"].to_list()) == ["a", "b", "c"]
    assert set(result["environment_id"].to_list()) == {DATED_ID}


def test_results_keep_their_environment_ids_without_an_environments_table(tmp_path):
    lazy_df = pl.DataFrame([make_row(environment_id=REHASHED_ID, variable="a")]).lazy()

    database = BenchmarkDatabase(db_directory=tmp_path)
    result = database._preprocess_results(lazy_df).collect()

    assert result["environment_id"].to_list() == [REHASHED_ID]
