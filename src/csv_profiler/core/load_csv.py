from __future__ import annotations

import csv
from pathlib import Path

from csv_profiler.detection.delimiter import detect_delimiter, is_empty_row
from csv_profiler.models.data_classes import CsvLoadResult, ParsedCsv

MAX_ROWS = 100_000


def load_csv(path: Path | str, delimiter: str | None = None) -> CsvLoadResult:
    file_path = Path(path)
    check_errors(file_path)

    with file_path.open("r", encoding="utf-8", newline="") as f:
        resolved_delimiter = delimiter if delimiter is not None else detect_delimiter(f)
        reader = csv.reader(f, delimiter=resolved_delimiter)

        headers: list[str] = []
        for row in reader:
            if not is_empty_row(row) and not all(cell.strip() == "" for cell in row):
                headers = row
                break

        if not headers:
            raise ValueError(
                f"CSV file is empty or contains only blank lines: {file_path}"
            )

        records: list[list[str]] = []
        for row in reader:
            if is_empty_row(row):
                continue
            records.append(row)
            if len(records) > MAX_ROWS:
                raise ValueError(
                    f"Dataset exceeds v1 row limit ({MAX_ROWS} rows): {file_path}"
                )

    return CsvLoadResult(
        parsed=ParsedCsv(headers=headers, records=records),
        delimiter=resolved_delimiter,
    )


def check_errors(file_path: Path) -> None:
    if not file_path.exists():
        raise FileNotFoundError(f"Path does not exist: {file_path}")

    if file_path.is_dir():
        raise IsADirectoryError(f"Expected a file, but got a directory: {file_path}")

    if file_path.suffix.lower() != ".csv":
        raise ValueError(f"Path is not of a csv file: {file_path}")
