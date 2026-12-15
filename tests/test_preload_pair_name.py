import pytest

from nwb_benchmarks.database import BenchmarkVisualizer


@pytest.mark.parametrize(
    ("preloaded_name", "pair_name"),
    [
        ("hdf5 pynwb remfile preloaded with cache", "hdf5 pynwb remfile with cache"),
        ("hdf5 pynwb fsspec s3 preloaded no cache", "hdf5 pynwb fsspec s3 no cache"),
        ("hdf5 pynwb ros3 preloaded with cache", "hdf5 pynwb ros3"),
        ("hdf5 pynwb ros3", "hdf5 pynwb ros3"),
    ],
)
def test_preload_pair_name(preloaded_name, pair_name):
    assert BenchmarkVisualizer._preload_pair_name(preloaded_name) == pair_name
