from datetime import date

import pytest

from csv_profiler.core.header_analysis import get_header_summary
from csv_profiler.models.data_classes import (
    ColumnProfile,
    DataType,
    NonNumericHeaderSummary,
    NumericHeaderSummary,
)


@pytest.fixture()
def student_records() -> list[list[str]]:
    return [
        ["101", "85", "true", "2026-09-01", "A", ""],
        ["102", "92.5", "true", "2026-09-02", "A", "NA"],
        ["103", "74", "false", "2026-09-03", "B", "null"],
        ["104", "NA", "true", "2026-09-04", "C", ""],
        ["105", "68", "false", "2026-09-05", "C", "none"],
    ]


@pytest.fixture()
def student_profiles() -> list[ColumnProfile]:
    return [
        ColumnProfile(
            name="student_id",
            inferred_type=DataType.NUMERIC,
            user_selected_type=None,
            missing="0(0.00%)",
            possible_id=True,
            non_null_count=5,
        ),
        ColumnProfile(
            name="score",
            inferred_type=DataType.NUMERIC,
            user_selected_type=None,
            missing="1(20.00%)",
            possible_id=False,
            non_null_count=4,
        ),
        ColumnProfile(
            name="passed",
            inferred_type=DataType.BOOLEAN,
            user_selected_type=None,
            missing="0(0.00%)",
            possible_id=False,
            non_null_count=5,
        ),
        ColumnProfile(
            name="exam_date",
            inferred_type=DataType.DATE,
            user_selected_type=None,
            missing="0(0.00%)",
            possible_id=False,
            non_null_count=5,
        ),
        ColumnProfile(
            name="grade",
            inferred_type=DataType.CATEGORICAL,
            user_selected_type=None,
            missing="0(0.00%)",
            possible_id=False,
            non_null_count=5,
        ),
        ColumnProfile(
            name="notes",
            inferred_type=DataType.CATEGORICAL,
            user_selected_type=None,
            missing="5(100.00%)",
            possible_id=False,
            non_null_count=0,
        ),
    ]


def test_numeric_summary_happy_path(
    student_profiles: list[ColumnProfile],
    student_records: list[list[str]],
) -> None:
    # Column 2 is "score": [85, 92.5, 74, 68] -> mean 79.875, median 79.5
    got = get_header_summary(2, student_profiles, student_records)

    assert got == NumericHeaderSummary(
        valid_N=4,
        missing="1(20.00%)",
        mean=79.875,
        median=79.5,
    )


def test_categorical_summary_happy_path(
    student_profiles: list[ColumnProfile],
    student_records: list[list[str]],
) -> None:
    # Column 5 is "grade": ["A", "A", "B", "C", "C"]
    got = get_header_summary(5, student_profiles, student_records)

    assert isinstance(got, NonNumericHeaderSummary)
    assert got.valid_N == 5
    assert got.missing == "0(0.00%)"
    assert got.unique == 3
    assert got.most_frequent in {
        "A",
        "C",
    }  # tie-safe unless your stats helper breaks ties deterministically


def test_date_summary_returns_earliest_and_latest(
    student_profiles: list[ColumnProfile],
    student_records: list[list[str]],
) -> None:
    # Column 4 is "exam_date"
    got = get_header_summary(4, student_profiles, student_records)

    assert isinstance(got, NonNumericHeaderSummary)
    assert got.earliest == date(2026, 9, 1)
    assert got.latest == date(2026, 9, 5)


def test_numeric_profile_with_non_numeric_values_raises_clear_error(
    student_records: list[list[str]],
) -> None:
    mismatched_profiles = [
        ColumnProfile(
            name="grade",
            inferred_type=DataType.NUMERIC,  # wrong inferred type for A/B/C
            user_selected_type=None,
            missing="0(0.00%)",
            possible_id=False,
            non_null_count=5,
        )
    ]
    grade_only_records = [[row[4]] for row in student_records]

    with pytest.raises(ValueError, match="No valid float values remaining"):
        get_header_summary(1, mismatched_profiles, grade_only_records)


def test_user_override_to_categorical_skips_numeric_summary(
    student_profiles: list[ColumnProfile],
    student_records: list[list[str]],
) -> None:
    student_profiles[1].user_selected_type = DataType.CATEGORICAL

    got = get_header_summary(2, student_profiles, student_records)

    assert isinstance(got, NonNumericHeaderSummary)


@pytest.mark.parametrize("bad_index", [0, -1, 99])
def test_out_of_range_header_index_raises(
    bad_index: int,
    student_profiles: list[ColumnProfile],
    student_records: list[list[str]],
) -> None:
    with pytest.raises(IndexError, match="out of range"):
        get_header_summary(bad_index, student_profiles, student_records)


@pytest.mark.parametrize(
    ("header_idx", "override_type", "expected_error", "match"),
    [
        pytest.param(
            4,  # exam_date (valid DATE) -> forced to NUMERIC
            DataType.NUMERIC,
            ValueError,
            "No valid float values remaining",
            id="date_column_overridden_to_numeric",
        ),
        pytest.param(
            2,  # score (valid NUMERIC) -> forced to DATE
            DataType.DATE,
            (ValueError, TypeError),
            r".+",
            id="numeric_column_overridden_to_date",
        ),
    ],
)
def test_user_override_to_incompatible_type_raises(
    header_idx: int,
    override_type: DataType,
    expected_error: type[Exception] | tuple[type[Exception], ...],
    match: str,
    student_profiles: list[ColumnProfile],
    student_records: list[list[str]],
) -> None:
    student_profiles[header_idx - 1].user_selected_type = override_type

    with pytest.raises(expected_error, match=match):
        get_header_summary(header_idx, student_profiles, student_records)
