from pathlib import Path

import pytest

from csv_profiler.main import open_csv


# a reusable fixture represent a temp file
@pytest.fixture
def txt_file(tmp_path: Path) -> Path:
    path = tmp_path / "notes.txt"
    path.write_text("just text here\n", encoding="utf-8", newline="")
    return path


# a resuable fixture for a temp directory
@pytest.fixture
def csv_dir(tmp_path: Path) -> Path:
    directory = tmp_path / "folder.csv"
    directory.mkdir()
    return directory


# tests what happens if you pass no csv file
def test_open_csv_missing_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        open_csv(tmp_path / "missing.csv")


# tests wrong file extention
def test_open_csv_wrong_extention(txt_file: Path) -> None:
    with pytest.raises(ValueError):
        open_csv(txt_file)


# tests if a directory is passed instead of a csv file
def test_open_csv_directory(csv_dir: Path) -> None:
    with pytest.raises(IsADirectoryError):
        open_csv(csv_dir)


# tests the default path and it's quirks
ARGS = ["name", "sample_csv", "expected_data"]
CASES = [
    (
        "headers_only",
        "id,name\n",
        [],
    ),
    (
        "quoted_commas",
        'id,name\n1,"hello, world"\n',
        [
            {"id": "1", "name": "hello, world"},
        ],
    ),
    (
        "default",
        "id,name\n1,alice\n2,bob\n",
        [
            {"id": "1", "name": "alice"},
            {"id": "2", "name": "bob"},
        ],
    ),
]


@pytest.mark.parametrize(ARGS, CASES, ids=[c[0] for c in CASES])
def test_open_csv(
    tmp_path: Path, name: str, sample_csv: str, expected_data: list[dict[str, str]]
):
    csv_file = tmp_path / f"{name}.csv"
    csv_file.write_text(sample_csv, encoding="utf-8", newline="")

    assert open_csv(csv_file) == expected_data
