from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

from csv_profiler.core.load_csv import load_csv
from csv_profiler.core.profile_csv import get_dataset_stats
from csv_profiler.models.data_classes import DatasetStat, ParsedCsv


# Frozen instance test
def test_dataset_stat_is_frozen() -> None:
    stat = DatasetStat(columns=2, rows=5, missing="1(10.00%)", malformed_row_count=0)

    with pytest.raises(FrozenInstanceError):
        stat.rows = 10  # type: ignore[misc]


# Expected instance test
def test_dataset_stat_from_profiler_matches_expected_type() -> None:
    parsed = ParsedCsv(
        headers=["id", "name", "email"],
        records=[["1", "alice", ""], ["2", "  ", "bob@example.com"]],
    )
    got = get_dataset_stats(parsed)
    want = DatasetStat(
        columns=3,
        rows=2,
        missing="2(33.33%)",
        malformed_row_count=0,
    )

    assert isinstance(got, DatasetStat)
    assert got == want


SAMPLE_CSV = Path(__file__).resolve().parent / "fixtures" / "sample.csv"


# sample csv test
@pytest.mark.skipif(not SAMPLE_CSV.exists(), reason="Local sample CSV not present")
def test_dataset_stat_customers_sample() -> None:
    loaded = load_csv(SAMPLE_CSV)
    got = get_dataset_stats(loaded.parsed)
    want = DatasetStat(
        columns=12,
        rows=100,
        missing="0(0.00%)",
        malformed_row_count=0,
    )

    assert got == want


STRUCTURAL_DISTINCTION_CASES = [
    pytest.param(
        ParsedCsv(headers=["id", "name"], records=[["1", ""]]),
        DatasetStat(columns=2, rows=1, missing="1(50.00%)", malformed_row_count=0),
        id="empty_cell_valid_width",
    ),
    pytest.param(
        ParsedCsv(headers=["id", "name"], records=[["1"]]),
        DatasetStat(columns=2, rows=1, missing="0(0.00%)", malformed_row_count=1),
        id="short_row_absent_field_not_missing",
    ),
    pytest.param(
        ParsedCsv(headers=["id", "name"], records=[["1", "alice", "extra"]]),
        DatasetStat(columns=2, rows=1, missing="0(0.00%)", malformed_row_count=1),
        id="extra_field_only",
    ),
    pytest.param(
        ParsedCsv(headers=["id", "name"], records=[["", "alice", "extra"]]),
        DatasetStat(columns=2, rows=1, missing="1(50.00%)", malformed_row_count=1),
        id="empty_cell_and_extra_field",
    ),
]


# parametrized test for different structural cases
@pytest.mark.parametrize(("parsed", "expected"), STRUCTURAL_DISTINCTION_CASES)
def test_dataset_stat_structural_vs_missing_distinction(
    parsed: ParsedCsv, expected: DatasetStat
) -> None:
    assert get_dataset_stats(parsed) == expected


# parametrized test for missing parsed values
@pytest.mark.parametrize(
    "parsed",
    [
        pytest.param(ParsedCsv(headers=[], records=[["1"]]), id="no_headers"),
        pytest.param(ParsedCsv(headers=["id"], records=[]), id="no_records"),
    ],
)
def test_get_dataset_stats_rejects_empty_headers_or_records(parsed: ParsedCsv) -> None:
    with pytest.raises(ValueError, match="at least one header and one row"):
        get_dataset_stats(parsed)


# malformed row count test
def test_dataset_stat_tracks_malformed_row_count() -> None:
    parsed = ParsedCsv(
        headers=["id", "name"],
        records=[
            ["1", "alice", "extra_a"],
            ["2", "bob", "extra_b", "extra_c"],
            ["3", "cara"],
        ],
    )
    got = get_dataset_stats(parsed)
    want = DatasetStat(
        columns=2,
        rows=3,
        missing="0(0.00%)",
        malformed_row_count=2,
    )

    assert got == want
