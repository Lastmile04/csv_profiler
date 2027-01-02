from __future__ import annotations

import math
import re
from datetime import date

from csv_profiler.models.data_classes import ColumnProfile, DataType, ParsedCsv

MISSING_VALUES = {"", "na", "n/a", "null", "none", "nan"}
BOOL_VALUES = {"true", "false", "yes", "no", "y", "n"}
ID_TOKEN_RE = re.compile(r"(^|[_-])(id|uuid|guid|key|code|sku|rowid)($|[_-])")

NUMBER_TO_TYPE: dict[int, DataType] = {
    1: DataType.NUMERIC,
    2: DataType.BOOLEAN,
    3: DataType.DATE,
    4: DataType.CATEGORICAL,
    5: DataType.IGNORE,
}


def _classify_value(val: str) -> DataType:
    lowered = val.lower().strip()

    if lowered in BOOL_VALUES:
        return DataType.BOOLEAN

    try:
        num = float(lowered)
        if math.isfinite(num):
            return DataType.NUMERIC
    except ValueError:
        pass

    try:
        date.fromisoformat(lowered)
        return DataType.DATE
    except ValueError:
        pass

    return DataType.CATEGORICAL


def infer_column_type(values: list[str]) -> DataType:
    non_empty = [v for v in values if v]
    if not non_empty:
        return DataType.CATEGORICAL

    seen = {_classify_value(v) for v in non_empty}
    if len(seen) == 1:
        return next(iter(seen))
    return DataType.MIXED


def is_missing(cell: object) -> bool:
    if cell is None:
        return True
    return str(cell).strip().lower() in MISSING_VALUES


def is_id_like_name(name: str) -> bool:
    normalized = name.strip().lower()
    return normalized == "id" or bool(ID_TOKEN_RE.search(normalized))


def coerce_numeric(values: list[str]) -> tuple[list[float], int]:
    valid: list[float] = []
    invalid = 0

    for val in values:
        text = val.strip()
        if not text or "_" in text:
            invalid += 1
            continue
        try:
            num = float(text)
        except ValueError:
            invalid += 1
            continue
        if not math.isfinite(num):
            invalid += 1
            continue
        valid.append(num)

    return valid, invalid


def is_possible_id(name: str, values: list[str]) -> bool:
    if not values:
        return False
    unique_ratio = len(set(values)) / len(values)
    return unique_ratio == 1.0 and is_id_like_name(name)


def get_column_values(idx: int, records: list[list[str]]) -> list[str]:
    return [str(record[idx]) if idx < len(record) else "" for record in records]


def filter_missing_values(values: list[str]) -> list[str]:
    return [v for v in values if not is_missing(v)]


def get_column_stat(parsed_csv: ParsedCsv) -> list[ColumnProfile]:
    headers = parsed_csv.headers
    records = parsed_csv.records
    row_count = len(records)
    results: list[ColumnProfile] = []

    for col_idx, name in enumerate(headers):
        values = get_column_values(col_idx, records)
        cleaned_values: list[str] = []
        missing_count = 0

        for val in values:
            if is_missing(val):
                missing_count += 1
            else:
                cleaned_values.append(val)

        non_null_count = len(cleaned_values)
        inferred = infer_column_type(cleaned_values)
        missing_pct = (missing_count / row_count * 100) if row_count else 0.0

        results.append(
            ColumnProfile(
                name=name,
                inferred_type=inferred,
                missing=f"{missing_count}({missing_pct:.2f}%)",
                possible_id=is_possible_id(name, cleaned_values),
                non_null_count=non_null_count,
            )
        )

    return results


def get_user_type_options() -> None:
    print(
        "Type the column 1-based number and the type id to override:\n"
        "1 -> numeric, 2 -> boolean, 3 -> date, 4 -> categorical, 5 -> ignore"
    )


def user_type_selection(
    column_profile_list: list[ColumnProfile],
    column_id: int,
    type_id: int,
) -> ColumnProfile:
    if isinstance(column_id, bool) or not isinstance(column_id, int):
        raise TypeError(f"column_id must be int, got {type(column_id).__name__}")

    if type_id not in NUMBER_TO_TYPE:
        valid = ", ".join(f"{k}={v.value}" for k, v in NUMBER_TO_TYPE.items())
        raise ValueError(f"Invalid type_id {type_id!r}. Expected one of: {valid}")

    if column_id < 1 or column_id > len(column_profile_list):
        raise IndexError(
            f"Column index {column_id} out of range (1..{len(column_profile_list)})"
        )

    profile = column_profile_list[column_id - 1]
    profile.user_selected_type = NUMBER_TO_TYPE[type_id]
    return profile
