from dataclasses import dataclass
from enum import StrEnum


@dataclass(frozen=True)
class ParsedCsv:
    headers: list[str]
    records: list[list[str]]


@dataclass(frozen=True)
class DatasetStat:
    columns: int
    rows: int
    missing: str
    malformed_row_count: int


@dataclass(frozen=True)
class CsvLoadResult:
    parsed: ParsedCsv
    delimiter: str


class DataType(StrEnum):
    NUMERIC = "numeric"
    DATE = "date"
    BOOLEAN = "boolean"
    CATEGORICAL = "categorical"
    IGNORE = "ignore"
    MIXED = "mixed"


@dataclass
class ColumnProfile:
    name: str = ""
    inferred_type: DataType = DataType.IGNORE
    user_selected_type: DataType = DataType.IGNORE
    missing: str = ""
    possible_id: bool = False
    non_null_count: int = 0
