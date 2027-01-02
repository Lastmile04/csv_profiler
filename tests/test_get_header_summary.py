from dataclasses import replace
from datetime import date

import pytest
from tests.profile_builder import make_profile

from csv_profiler.core.header_summary import get_header_summary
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
        make_profile("student_id", inferred_type=DataType.NUMERIC, possible_id=True),
        make_profile(
            "score",
            inferred_type=DataType.NUMERIC,
            missing="1(20.00%)",
            non_null_count=4,
        ),
        make_profile("passed", inferred_type=DataType.BOOLEAN),
        make_profile("exam_date", inferred_type=DataType.DATE),
        make_profile("grade", inferred_type=DataType.CATEGORICAL),
        make_profile(
            "notes",
            inferred_type=DataType.CATEGORICAL,
            missing="5(100.00%)",
            non_null_count=0,
        ),
    ]


COL_SCORE = 2
COL_EXAM_DATE = 4
COL_GRADE = 5


def _column_values(records: list[list[str]], col_index: int) -> list[str]:
    idx = col_index - 1
    return [row[idx] if idx < len(row) else "" for row in records]


def test_numeric_summary_happy_path(
    student_profiles: list[ColumnProfile],
    student_records: list[list[str]],
) -> None:
    profile = student_profiles[COL_SCORE - 1]
    values = _column_values(student_records, COL_SCORE)

    got = get_header_summary(profile, values)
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
    profile = student_profiles[COL_GRADE - 1]
    values = _column_values(student_records, COL_GRADE)

    got = get_header_summary(profile, values)
    assert isinstance(got, NonNumericHeaderSummary)
    assert got.valid_N == 5
    assert got.missing == "0(0.00%)"
    assert got.unique == 3
    assert got.most_frequent in {"A", "C"}


def test_date_summary_returns_earliest_and_latest(
    student_profiles: list[ColumnProfile],
    student_records: list[list[str]],
) -> None:
    profile = student_profiles[COL_EXAM_DATE - 1]
    values = _column_values(student_records, COL_EXAM_DATE)

    got = get_header_summary(profile, values)
    assert isinstance(got, NonNumericHeaderSummary)
    assert got.earliest == date(2026, 9, 1)
    assert got.latest == date(2026, 9, 5)


def test_user_override_to_categorical_skips_numeric_summary(
    student_profiles: list[ColumnProfile],
    student_records: list[list[str]],
) -> None:
    profile = replace(
        student_profiles[COL_SCORE - 1],
        user_selected_type=DataType.CATEGORICAL,
    )
    values = _column_values(student_records, COL_SCORE)

    got = get_header_summary(profile, values)
    assert isinstance(got, NonNumericHeaderSummary)


def test_numeric_profile_with_non_numeric_values_raises_clear_error(
    student_records: list[list[str]],
) -> None:
    profile = make_profile("grade", inferred_type=DataType.NUMERIC)
    grade_values = _column_values(student_records, COL_GRADE)

    with pytest.raises(ValueError, match="No valid float values remaining"):
        get_header_summary(profile, grade_values)
