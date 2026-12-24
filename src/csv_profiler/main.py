import csv
from pathlib import Path

def open_csv(path: Path | str) -> list[dict[str, str]]:
    file_path = Path(path)
    if file_path.suffix.lower() != ".csv":
        raise ValueError("non csv files are not accpeted")
    with file_path.open("r", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))

