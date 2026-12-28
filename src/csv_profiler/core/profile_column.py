import math
import re
from datetime import date

from csv_profiler.models.data_classes import ColumnProfile, DataType, ParsedCsv

MISSING_VALUES = {"", "na", "n/a", "null", "none", "nan"}
BOOL_VALUES = {"true", "false", "yes", "no", "y", "n"}
ID_TOKEN_RE = re.compile(r"(^|[_-])(id|uuid|guid|key|code|sku|rowid)($|[_-])")


def infer_column_type(values: list[str]) -> DataType:
    if not values:
        return DataType.IGNORE

    seen_types = {_classify_value(val) for val in values}
    if len(seen_types) == 1:
        return seen_types.pop()

    return DataType.CATEGORICAL


def is_missing(cell: object) -> bool:
    if cell is None:
        return True
    return str(cell).strip().lower() in MISSING_VALUES


def is_id_like_name(name: str) -> bool:
    normalized = name.strip().lower()
    return normalized == "id" or bool(ID_TOKEN_RE.search(normalized))


def _classify_value(val: str) -> DataType:
    lowered = val.lower()

    if lowered in BOOL_VALUES:
        return DataType.BOOLEAN

    try:
        num = float(val)
        if math.isfinite(num):
            return DataType.NUMERIC
    except ValueError:
        pass

    try:
        date.fromisoformat(val)
        return DataType.DATE
    except ValueError:
        pass

    return DataType.CATEGORICAL


def get_column_stat(parsed_csv: ParsedCsv) -> list[ColumnProfile]:
    headers = parsed_csv.headers
    records = parsed_csv.records
    row_count = len(records)
    results: list[ColumnProfile] = []

    for col_idx, name in enumerate(headers):
        missing_count = 0
        values: list[str] = []

        for record in records:
            raw = record[col_idx] if col_idx < len(record) else ""
            if is_missing(raw):
                missing_count += 1
                continue

            values.append(str(raw).strip())

        inferred = infer_column_type(values)
        missing_pct = (missing_count / row_count * 100) if row_count else 0.0
        possible_id = (
            inferred == DataType.NUMERIC
            and len(values) > 0
            and len(set(values)) == len(values)
            and is_id_like_name(name)
        )

        results.append(
            ColumnProfile(
                name=name,
                inferred_type=inferred,
                missing=f"{missing_count}({missing_pct:.2f}%)",
                possible_id=possible_id,
                null_non_count=0,
            )
        )

    return results
