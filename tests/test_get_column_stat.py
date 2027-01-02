import pytest

from csv_profiler.core.profile_column import (
    coerce_numeric,
    get_column_stat,
    infer_column_type,
    is_id_like_name,
    is_missing,
    is_possible_id,
    user_type_selection,
)
from csv_profiler.models.data_classes import ColumnProfile, DataType, ParsedCsv


@pytest.mark.parametrize(
    ("cell", "expected"),
    [
        (None, True),
        ("", True),
        ("   ", True),
        ("NA", True),
        ("n/a", True),
        ("NULL", True),
        ("None", True),
        ("NaN", True),
        ("0", False),
        ("false", False),
        ("broken", False),
    ],
)
def test_is_missing_edges(cell: object, expected: bool) -> None:
    assert is_missing(cell) is expected


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ([], DataType.CATEGORICAL),
        (["", "   "], DataType.CATEGORICAL),
        (["1", "2.5", "-3"], DataType.NUMERIC),
        (["yes", "NO", "true", "False"], DataType.BOOLEAN),
        (["2026-09-01", "2026-09-02"], DataType.DATE),
        (["A", "B", "C"], DataType.CATEGORICAL),
        (["101", "102", "broken"], DataType.MIXED),
        (["100", "true"], DataType.MIXED),
        (["100", "2026-09-01"], DataType.MIXED),
    ],
)
def test_infer_column_type_edges(values: list[str], expected: DataType) -> None:
    assert infer_column_type(values) == expected


@pytest.mark.parametrize(
    ("values", "expected_valid", "expected_invalid"),
    [
        ([], [], 0),
        (["1", "2.5", "-3.0"], [1.0, 2.5, -3.0], 0),
        (["10", "broken", "20.5"], [10.0, 20.5], 1),
        (["1_000", "200"], [200.0], 1),
        (["inf", "-inf", "nan", "5"], [5.0], 3),
        (["  ", ""], [], 2),
    ],
)
def test_coerce_numeric_edges(
    values: list[str], expected_valid: list[float], expected_invalid: int
) -> None:
    valid, invalid = coerce_numeric(values)
    assert valid == expected_valid
    assert invalid == expected_invalid


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("id", True),
        ("ID", True),
        ("student_id", True),
        ("user-uuid", True),
        ("order_code", True),
        ("sku_ref", True),
        ("score", False),
        ("name", False),
    ],
)
def test_is_id_like_name_edges(name: str, expected: bool) -> None:
    assert is_id_like_name(name) is expected


@pytest.mark.parametrize(
    ("name", "values", "expected"),
    [
        ("student_id", [], False),
        ("student_id", ["1", "2", "3"], True),
        ("order_uuid", ["u-1", "u-2", "u-3"], True),
        ("student_id", ["1", "1", "3"], False),
        ("exam_score", ["68", "74", "81"], False),
    ],
)
def test_is_possible_id_edges(name: str, values: list[str], expected: bool) -> None:
    assert is_possible_id(name, values) is expected


def test_get_column_stat_empty_records_defaults_to_categorical() -> None:
    parsed = ParsedCsv(headers=["empty_col", "id"], records=[])
    profiles = get_column_stat(parsed)

    assert profiles == [
        ColumnProfile(
            name="empty_col",
            inferred_type=DataType.CATEGORICAL,
            user_selected_type=None,
            missing="0(0.00%)",
            possible_id=False,
            non_null_count=0,
        ),
        ColumnProfile(
            name="id",
            inferred_type=DataType.CATEGORICAL,
            user_selected_type=None,
            missing="0(0.00%)",
            possible_id=False,
            non_null_count=0,
        ),
    ]


def test_get_column_stat_short_rows_mixed_and_all_missing_columns() -> None:
    parsed = ParsedCsv(
        headers=["id", "mixed_col", "all_missing"],
        records=[
            ["1", "10", ""],
            ["2", "oops"],  # short row: missing all_missing + mixed_col
            ["3", "NA", "null"],
        ],
    )
    profiles = get_column_stat(parsed)

    assert profiles[0].non_null_count == 3
    assert profiles[0].inferred_type == DataType.NUMERIC
    assert profiles[0].possible_id is True

    assert profiles[1].inferred_type == DataType.MIXED
    assert profiles[1].missing == "1(33.33%)"
    assert profiles[1].non_null_count == 2

    assert profiles[2].inferred_type == DataType.CATEGORICAL
    assert profiles[2].missing == "3(100.00%)"
    assert profiles[2].non_null_count == 0


def test_user_type_selection_by_1_based_index() -> None:
    profiles = [
        ColumnProfile(inferred_type=DataType.MIXED),
        ColumnProfile(inferred_type=DataType.CATEGORICAL),
    ]

    updated_by_index = user_type_selection(profiles, 2, 5)
    assert updated_by_index.user_selected_type == DataType.IGNORE


NUMERIC_TYPE_ID = 1
IGNORE_TYPE_ID = 5


@pytest.mark.parametrize(
    ("column_selector", "type_id", "expected_error"),
    [
        pytest.param(0, NUMERIC_TYPE_ID, IndexError, id="index_below_1_based_min"),
        pytest.param(-1, NUMERIC_TYPE_ID, IndexError, id="negative_index"),
        pytest.param(2, NUMERIC_TYPE_ID, IndexError, id="index_above_profile_count"),
        pytest.param(True, NUMERIC_TYPE_ID, TypeError, id="bool_rejected"),
        pytest.param(
            "col_a", NUMERIC_TYPE_ID, TypeError, id="string_name_not_supported"
        ),
        pytest.param(1.5, NUMERIC_TYPE_ID, TypeError, id="float_index_rejected"),
        pytest.param(1, 0, ValueError, id="type_id_below_valid_range"),
        pytest.param(1, 99, ValueError, id="type_id_above_valid_range"),
    ],
)
def test_user_type_selection_rejects_invalid_selector_or_type_id(
    column_selector: object,
    type_id: int,
    expected_error: type[Exception],
) -> None:
    profiles = [ColumnProfile(name="col_a", inferred_type=DataType.NUMERIC)]

    with pytest.raises(expected_error):
        user_type_selection(profiles, column_selector, type_id)  # type: ignore[arg-type]

    assert profiles[0].user_selected_type is None
