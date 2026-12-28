import pytest

from csv_profiler.core.profile_column import get_column_stat
from csv_profiler.models.data_classes import ColumnProfile, DataType, ParsedCsv

COLUMN_AND_DETECTED_TYPE_CASES = [
    pytest.param(
        ParsedCsv(
            headers=[
                "student_id",
                "hours_studied",
                "exam_score",
                "group",
                "completed",
                "study_date",
            ],
            records=[
                ["1001", "2.5", "68", "A", "yes", "2026-09-01"],
                ["1002", "4.0", "74", "B", "yes", "2026-09-02"],
                ["1003", "5.5", "81", "A", "yes", "2026-09-02"],
                ["1004", "3.0", "71", "B", "no", "2026-09-03"],
                ["1005", "6.5", "88", "A", "yes", "2026-09-04"],
                ["1006", "7.0", "91", "A", "yes", "2026-09-05"],
                ["1007", "4.5", "77", "B", "yes", "2026-09-05"],
                ["1008", "1.5", "62", "C", "no", "2026-09-06"],
                ["1009", "8.0", "95", "A", "yes", "2026-09-07"],
                ["1010", "5.0", "80", "B", "yes", "2026-09-08"],
                ["1011", "6.0", "85", "A", "yes", "2026-09-08"],
                ["1012", "3.5", "73", "C", "no", "2026-09-09"],
                ["1013", "4.2", "76", "B", "yes", "2026-09-10"],
                ["1014", "7.5", "93", "A", "yes", "2026-09-10"],
                ["1015", "2.0", "66", "C", "no", "2026-09-11"],
                ["1016", "5.8", "84", "B", "yes", "2026-09-12"],
                ["1017", "6.2", "86", "A", "yes", "2026-09-12"],
                ["1018", "4.8", "79", "B", "yes", "2026-09-13"],
                ["1019", "3.8", "NA", "C", "no", "2026-09-14"],
                ["1020", "9.5", "54", "A", "yes", "2026-09-15"],
            ],
        ),
        [
            ColumnProfile(
                name="student_id",
                inferred_type=DataType.NUMERIC,
                missing="0(0.00%)",
                possible_id=True,
                null_non_count=0,
            ),
            ColumnProfile(
                name="hours_studied",
                inferred_type=DataType.NUMERIC,
                missing="0(0.00%)",
                possible_id=False,
                null_non_count=0,
            ),
            ColumnProfile(
                name="exam_score",
                inferred_type=DataType.NUMERIC,
                missing="1(5.00%)",
                possible_id=False,
                null_non_count=0,
            ),
            ColumnProfile(
                name="group",
                inferred_type=DataType.CATEGORICAL,
                missing="0(0.00%)",
                possible_id=False,
                null_non_count=0,
            ),
            ColumnProfile(
                name="completed",
                inferred_type=DataType.BOOLEAN,
                missing="0(0.00%)",
                possible_id=False,
                null_non_count=0,
            ),
            ColumnProfile(
                name="study_date",
                inferred_type=DataType.DATE,
                missing="0(0.00%)",
                possible_id=False,
                null_non_count=0,
            ),
        ],
        id="student_scores_mixed_types_with_one_na",
    )
]


@pytest.mark.parametrize(
    ("parsed_cases", "expected_results"), COLUMN_AND_DETECTED_TYPE_CASES
)
def test_profile_column(
    parsed_cases: ParsedCsv, expected_results: list[ColumnProfile]
) -> None:
    assert get_column_stat(parsed_cases) == expected_results
