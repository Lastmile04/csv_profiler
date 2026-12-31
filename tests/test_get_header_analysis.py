import pytest
from csv_profiler.models.data_classes import ColumnProfile, DataType


column_values = {
    "student_id": ["101", "102", "103", "104", "105"],
    "score": ["85", "92.5", "74", "NA", "68"],
    "passed": ["true", "true", "false", "true", "false"],
    "exam_date": ["2026-09-01", "2026-09-02", "2026-09-03", "2026-09-04", "2026-09-05"],
    "grade": ["A", "A", "B", "C", "C"],
    "notes": ["", "NA", "null", "", "none"],
}

sample_column_profiles = [
    ColumnProfile(
        name="student_id",
        inferred_type=DataType.NUMERIC,
        user_selected_type=None,
        missing="0(0.00%)",
        possible_id=True,
        non_null_count=50,
    ),
    ColumnProfile(
        name="order_uuid",
        inferred_type=DataType.CATEGORICAL,
        user_selected_type=None,
        missing="1(2.00%)",
        possible_id=True,
        non_null_count=49,
    ),
    ColumnProfile(
        name="session_duration_sec",
        inferred_type=DataType.NUMERIC,
        user_selected_type=DataType.NUMERIC,
        missing="4(8.00%)",
        possible_id=False,
        non_null_count=46,
    ),
    ColumnProfile(
        name="is_verified",
        inferred_type=DataType.BOOLEAN,
        user_selected_type=None,
        missing="0(0.00%)",
        possible_id=False,
        non_null_count=50,
    ),
    ColumnProfile(
        name="created_at",
        inferred_type=DataType.DATE,
        user_selected_type=None,
        missing="2(4.00%)",
        possible_id=False,
        non_null_count=48,
    ),
    ColumnProfile(
        name="raw_payload",
        inferred_type=DataType.MIXED,
        user_selected_type=None,
        missing="15(30.00%)",
        possible_id=False,
        non_null_count=35,
    ),
    ColumnProfile(
        name="internal_notes",
        inferred_type=DataType.CATEGORICAL,
        user_selected_type=None,
        missing="50(100.00%)",
        possible_id=False,
        non_null_count=0,
    ),
]
