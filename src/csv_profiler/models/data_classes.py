from dataclasses import dataclass
from datetime import date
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
    user_selected_type: DataType | None = None
    missing: str = ""
    possible_id: bool = False
    non_null_count: int = 0


@dataclass(frozen=True)
class NumericHeaderSummary:
    valid_N: int = 0
    missing: str = "0(0.00%)"
    mean: float = 0
    median: float = 0


@dataclass(frozen=True)
class NonNumericHeaderSummary:
    valid_N: int = 0
    missing: str = "0(0.00%)"
    unique: int = 0
    most_frequent: str = ""
    earliest: date | None = None
    latest: date | None = None


@dataclass(frozen=True)
class HeaderAnalysis:
    count: int = 0
    mean: float = 0
    median: float = 0
    mode: str | int | float = "No repeated mode"
    minimum: int | float = 0
    maximum: int | float = 0
    h_range: int | float = 0
    h_sum: int | float = 0
