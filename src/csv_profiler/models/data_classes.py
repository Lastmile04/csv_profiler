from dataclasses import dataclass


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
