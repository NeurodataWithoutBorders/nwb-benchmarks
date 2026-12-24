import warnings

import numpy as np
import pytest

pd = pytest.importorskip("pandas")
pytest.importorskip("polars")
pytest.importorskip("seaborn")

from nwb_benchmarks.database import BenchmarkVisualizer

ENVIRONMENTS = {"environment-a": "2025-06-30", "environment-b": "2026-10-07"}
MODALITIES = ["Ecephys", "Ophys"]
SLICE_NUMBERS = [1, 2, 3, 4, 5]
METRIC = "amount_downloaded_in_bytes"

RUNTIME_RATIO = "ordinary_runtime_median_ratio_with_over_no_cache"
PRELOAD_RUNTIME_RATIO = "ordinary_runtime_median_ratio_preloaded_over_not_preloaded"


def matched_row(**overrides) -> dict:
    row = dict(
        environment_id="environment-a",
        environment_date="2025-06-30",
        benchmark_family="remote_slicing",
        modality="Ecephys",
        benchmark_name_clean="hdf5 pynwb remfile no cache",
        is_preloaded=False,
        slice_number=1,
        scaling_value=100,
        ordinary_runtime_median=1.0,
        **{METRIC: 1000.0},
    )
    row.update(overrides)
    return row


def make_matched_table() -> pd.DataFrame:
    """
    A matched-conditions table in which the effect of the cache and of preloading depends on the slice number only.

    Without a cache a slice takes 10 s and with one `slice_number` s. Preloading divides either time by twice the
    slice number. File reads have no slice number: 4 s without a cache, 2 s with one, 1 s when preloaded.
    """
    rows = []
    for environment_id, environment_date in ENVIRONMENTS.items():
        for modality in MODALITIES:
            environment = dict(environment_id=environment_id, environment_date=environment_date, modality=modality)
            for slice_number in SLICE_NUMBERS:
                for cache_state, runtime in [("no cache", 10.0), ("with cache", float(slice_number))]:
                    for is_preloaded in [False, True]:
                        rows.append(
                            matched_row(
                                **environment,
                                benchmark_name_clean=f"hdf5 pynwb remfile {cache_state}",
                                is_preloaded=is_preloaded,
                                slice_number=slice_number,
                                scaling_value=100 * slice_number,
                                ordinary_runtime_median=runtime / (2 * slice_number) if is_preloaded else runtime,
                                # Nothing is downloaded with a cache, and nothing at all without one for slice 1.
                                **{METRIC: 0.0 if cache_state == "with cache" or slice_number == 1 else 1000.0},
                            )
                        )
            for cache_state, runtime in [("no cache", 4.0), ("with cache", 2.0)]:
                for is_preloaded in [False, True]:
                    preloaded_name = "preloaded " if is_preloaded else ""
                    rows.append(
                        matched_row(
                            **environment,
                            benchmark_family="remote_file_reading_pynwb",
                            benchmark_name_clean=f"hdf5 pynwb remfile {preloaded_name}{cache_state}",
                            is_preloaded=is_preloaded,
                            slice_number=np.nan,
                            scaling_value=np.nan,
                            ordinary_runtime_median=1.0 if is_preloaded else runtime,
                        )
                    )
    return pd.DataFrame(rows)


@pytest.fixture
def visualizer(tmp_path) -> BenchmarkVisualizer:
    return BenchmarkVisualizer(output_directory=tmp_path / "figures")


def select(summary: pd.DataFrame, **values) -> pd.Series:
    mask = np.ones(len(summary), dtype=bool)
    for column, value in values.items():
        mask &= (summary[column] == value).to_numpy()
    assert mask.sum() == 1, f"expected exactly one row for {values}, got {mask.sum()}"
    return summary[mask].iloc[0]


def test_cache_summary_reports_the_range_of_the_pooled_ratios(visualizer):
    cache_pairs = visualizer._build_cache_effect_pair_table(make_matched_table(), [METRIC])
    summary = visualizer._summarize_cache_effect_pairs(cache_pairs, [METRIC])

    slicing = select(summary, benchmark_family="remote_slicing", modality="Ecephys", is_preloaded=False)
    # With-cache over no-cache runtime is slice_number / 10: one pooled median would hide a five-fold spread.
    assert slicing[f"{RUNTIME_RATIO}_median"] == pytest.approx(0.3)
    assert slicing[f"{RUNTIME_RATIO}_min"] == pytest.approx(0.1)
    assert slicing[f"{RUNTIME_RATIO}_max"] == pytest.approx(0.5)

    file_read = select(summary, benchmark_family="remote_file_reading_pynwb", modality="Ecephys", is_preloaded=False)
    assert file_read[f"{RUNTIME_RATIO}_min"] == file_read[f"{RUNTIME_RATIO}_max"] == pytest.approx(0.5)


def test_paired_conditions_n_counts_pooled_pairs_and_the_row_lists_what_was_pooled(visualizer):
    cache_pairs = visualizer._build_cache_effect_pair_table(make_matched_table(), [METRIC])
    summary = visualizer._summarize_cache_effect_pairs(cache_pairs, [METRIC])
    method_summary = visualizer._summarize_cache_effect_pairs_by_method(cache_pairs, [METRIC])

    slicing = select(summary, benchmark_family="remote_slicing", modality="Ecephys", is_preloaded=False)
    assert slicing["paired_conditions_n"] == len(ENVIRONMENTS) * len(SLICE_NUMBERS)
    assert slicing["environment_dates"] == "2025-06-30, 2026-10-07"
    assert slicing["slice_numbers"] == "1, 2, 3, 4, 5"

    # The per-method summary also pools the modalities.
    slicing_by_method = select(method_summary, benchmark_family="remote_slicing", is_preloaded=False)
    assert slicing_by_method["paired_conditions_n"] == len(ENVIRONMENTS) * len(MODALITIES) * len(SLICE_NUMBERS)
    assert slicing_by_method["modalities"] == "Ecephys, Ophys"
    assert slicing_by_method["slice_numbers"] == "1, 2, 3, 4, 5"

    # A file read has no slices: one pair per environment.
    file_read = select(summary, benchmark_family="remote_file_reading_pynwb", modality="Ecephys", is_preloaded=False)
    assert file_read["paired_conditions_n"] == len(ENVIRONMENTS)
    assert file_read["slice_numbers"] == ""


def test_preload_summary_reports_the_range_and_what_was_pooled(visualizer):
    preload_pairs = visualizer._build_preload_effect_pair_table(make_matched_table(), [METRIC])
    summary = visualizer._summarize_preload_effect_pairs(preload_pairs, [METRIC])

    slicing = select(
        summary, benchmark_family="remote_slicing", benchmark_name_clean="hdf5 pynwb remfile no cache", modality="Ophys"
    )
    # Preloaded over not preloaded runtime is 1 / (2 * slice_number).
    assert slicing[f"{PRELOAD_RUNTIME_RATIO}_median"] == pytest.approx(1 / 6)
    assert slicing[f"{PRELOAD_RUNTIME_RATIO}_min"] == pytest.approx(0.1)
    assert slicing[f"{PRELOAD_RUNTIME_RATIO}_max"] == pytest.approx(0.5)
    assert slicing["paired_conditions_n"] == len(ENVIRONMENTS) * len(SLICE_NUMBERS)
    assert slicing["environment_dates"] == "2025-06-30, 2026-10-07"
    assert slicing["slice_numbers"] == "1, 2, 3, 4, 5"

    file_read = select(
        summary,
        benchmark_family="remote_file_reading_pynwb",
        benchmark_name_clean="hdf5 pynwb remfile with cache",
        modality="Ophys",
    )
    assert file_read["paired_conditions_n"] == len(ENVIRONMENTS)
    assert file_read["slice_numbers"] == ""
    assert file_read[f"{PRELOAD_RUNTIME_RATIO}_min"] == file_read[f"{PRELOAD_RUNTIME_RATIO}_max"] == pytest.approx(0.5)


def test_range_ignores_undefined_ratios_and_is_undefined_without_any(visualizer):
    cache_pairs = visualizer._build_cache_effect_pair_table(make_matched_table(), [METRIC])
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        summary = visualizer._summarize_cache_effect_pairs(cache_pairs, [METRIC])

    # Slice 1 downloads nothing without a cache, so its ratio is undefined and is left out of the range.
    slicing = select(summary, benchmark_family="remote_slicing", modality="Ecephys", is_preloaded=False)
    assert slicing[f"{METRIC}_ratio_with_over_no_cache_min"] == 0.0
    assert slicing[f"{METRIC}_ratio_with_over_no_cache_max"] == 0.0

    only_slice_1 = cache_pairs[cache_pairs["slice_number"] == 1]
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        summary = visualizer._summarize_cache_effect_pairs(only_slice_1, [METRIC])
    slicing = select(summary, benchmark_family="remote_slicing", modality="Ecephys", is_preloaded=False)
    assert slicing["slice_numbers"] == "1"
    assert np.isnan(slicing[f"{METRIC}_ratio_with_over_no_cache_median"])
    assert np.isnan(slicing[f"{METRIC}_ratio_with_over_no_cache_min"])
    assert np.isnan(slicing[f"{METRIC}_ratio_with_over_no_cache_max"])


def test_written_summary_tables_put_the_range_next_to_the_median(tmp_path):
    tables_directory = tmp_path / "tables"
    visualizer = BenchmarkVisualizer(output_directory=tmp_path / "figures", summary_tables_directory=tables_directory)
    visualizer._set_environment_output_context("all", environment_caption_dates=list(ENVIRONMENTS.values()))
    matched_table = make_matched_table()

    visualizer._write_cache_effect_summaries(matched_table, [METRIC])
    visualizer._write_preload_effect_summaries(matched_table, [METRIC])

    for filename, ratio in [
        ("cache_effect_summary.csv", RUNTIME_RATIO),
        ("cache_effect_method_summary.csv", RUNTIME_RATIO),
        ("preload_effect_summary.csv", PRELOAD_RUNTIME_RATIO),
    ]:
        columns = pd.read_csv(tables_directory / "environments_all" / filename).columns.to_list()
        median_position = columns.index(f"{ratio}_median")
        assert columns[median_position : median_position + 3] == [f"{ratio}_median", f"{ratio}_min", f"{ratio}_max"]
        assert {"paired_conditions_n", "environment_dates", "slice_numbers"} <= set(columns)
