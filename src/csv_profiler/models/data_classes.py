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


@dataclass
class ColumnProfile:
    name: str = ""
    inferred_type: DataType = DataType.IGNORE
    missing: str = ""
    possible_id: bool = False
    null_non_count: int = 0
