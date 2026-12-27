# src/csv_profiler/core/load_csv
import csv
from pathlib import Path

from csv_profiler.detection.delimiter import detect_delimiter, is_empty_row
from csv_profiler.models.data_classes import CsvLoadResult, ParsedCsv


def load_csv(path: Path | str, delimiter: str | None = None) -> CsvLoadResult:
    file_path = Path(path)
    assert_errors(file_path)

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


def assert_errors(file_path: Path) -> None:
    if not file_path.exists():
        raise FileNotFoundError(f"Path does not exist: {file_path}")

    if file_path.is_dir():
        raise IsADirectoryError(f"Expected a file, but got a directory: {file_path}")

    if file_path.suffix.lower() != ".csv":
        raise ValueError(f"Path is not of a csv file: {file_path}")
