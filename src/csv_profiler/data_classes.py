from dataclasses import dataclass


@dataclass(frozen=True)
class ParsedCsv:
    headers: list[str]
    records: list[list[str]]


@dataclass(frozen=True)
class ProfiledData:
    columns: int
    rows: int
    missing: str


@dataclass(frozen=True)
class CsvLoadResult:
    parsed: ParsedCsv
    delimiter: str
