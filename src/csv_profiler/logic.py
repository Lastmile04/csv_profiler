# src/csv_profiler/logic.py
import csv
from pathlib import Path

from csv_profiler.data_classes import CsvLoadResult, ParsedCsv, ProfiledData
from csv_profiler.delimiter import detect_delimiter, is_empty_row


def load_csv(path: Path | str, delimiter: str | None = None) -> CsvLoadResult:
    file_path = Path(path)

    if not file_path.exists():
        raise FileNotFoundError(f"Path does not exist: {file_path}")

    if file_path.is_dir():
        raise IsADirectoryError(f"Expected a file, but got a directory: {file_path}")

    if file_path.suffix.lower() != ".csv":
        raise ValueError(f"Path is not of a csv file: {file_path}")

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

        records = [row for row in reader if not is_empty_row(row)]

    return CsvLoadResult(
        parsed=ParsedCsv(headers=headers, records=records), delimiter=resolved_delimiter
    )


def profile_csv(parsed_csv: ParsedCsv) -> ProfiledData:
    col = len(parsed_csv.headers)
    row = len(parsed_csv.records)

    total_cells = row * col
    missing_cells = 0
    for r in parsed_csv.records:
        missing_cells += col - len(r)

    missing_percentage = (missing_cells / total_cells) / 100
    return ProfiledData(
        columns=col, rows=row, missing=f"{missing_cells}({missing_percentage:.2f}%)"
    )
