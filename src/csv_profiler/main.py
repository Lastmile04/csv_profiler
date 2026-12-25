import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass
class CsvOutput:
    header: list[str]
    records: list[list[str]]


# todo: add missing records
def read_csv(path: Path | str) -> CsvOutput:
    file_path = Path(path)

    if not file_path.exists():
        raise FileNotFoundError(f"Path does not exist: {file_path}")

    if file_path.is_dir():
        raise IsADirectoryError(f"Expected a file, but got a directory: {file_path}")

    if not file_path.suffix == ".csv":
        raise ValueError(f"Path is not of a csv file: {file_path}")

    with file_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)

        header: list[str] = []
        for row in reader:
            if row:
                header = row
                break

        if not header:
            raise ValueError(
                f"CSV file is empty or contains only blank lines: {file_path}"
            )

        records = [row for row in reader if row]

    return CsvOutput(header=header, records=records)


def col_count(data: list[dict[str, str]]) -> int:
    return len(data)
