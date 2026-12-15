import polars as pl

from nwb_benchmarks.database import BenchmarkDatabase
from nwb_benchmarks.database._processing import EMPTY_CACHE_PRELOADED_READS


def test_names_cover_timing_and_network_tracking_for_each_cache_stack():
    assert len(EMPTY_CACHE_PRELOADED_READS) == 6
    assert (
        "time_remote_file_reading.HDF5PyNWBRemfilePreloadedWithCacheFileReadBenchmark"
        ".time_read_hdf5_pynwb_remfile_preloaded_with_cache"
    ) in EMPTY_CACHE_PRELOADED_READS


def test_environments_before_the_fix_or_without_a_version_are_flagged(tmp_path):
    pl.DataFrame(
        {
            "environment_id": ["old", "unknown", "fixed", "newer"],
            "nwb-benchmarks": ["0.3.1 (pypi_0)", None, "0.5.0 (pypi_0)", "0.10.2 (pypi_0)"],
        }
    ).write_parquet(tmp_path / "environments.parquet")
    db = BenchmarkDatabase(db_directory=tmp_path)
    assert db._environments_before_preloaded_cache_fix() == ["old", "unknown"]


def test_no_environments_file_flags_nothing(tmp_path):
    assert BenchmarkDatabase(db_directory=tmp_path)._environments_before_preloaded_cache_fix() == []
