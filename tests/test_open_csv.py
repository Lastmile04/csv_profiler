from pathlib import Path

import pytest

from csv_profiler.main import CsvOutput, read_csv


# a reusable fixture represent a temp file
@pytest.fixture
def txt_file(tmp_path: Path) -> Path:
    path = tmp_path / "notes.txt"
    path.write_text("just text here\n", encoding="utf-8", newline="")
    return path


# a reusable fixture for a temp directory
@pytest.fixture
def csv_dir(tmp_path: Path) -> Path:
    directory = tmp_path / "folder.csv"
    directory.mkdir()
    return directory

#                   === TESTS ===

# tests what happens if you pass no csv file
def test_read_csv_missing_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        read_csv(tmp_path / "missing.csv")


# tests wrong file extention
def test_read_csv_wrong_extension(txt_file: Path) -> None:
    with pytest.raises(ValueError):
        read_csv(txt_file)


ARGS = ["name", "sample_csv"]
CASES = [
        ("file_with_a_newline",'\n'),
        ("zero_bytes_file", ''),
]

@pytest.mark.parametrize(ARGS, CASES, ids=[c[0] for c in CASES])
# test error for only newline being in the csv
def test_read_csv_only_newline_and_zero_bytes_file(tmp_path: Path, name:str, sample_csv:str) -> None:
    csv_file = tmp_path / f"{name}.csv"
    csv_file.write_text(sample_csv, encoding="utf-8", newline="")

    with pytest.raises(ValueError):
        read_csv(csv_file)

# test error for zero bytes in csv
def test_read_csv_zero_bytes(tmp_path: Path) -> None:
    csv_file = tmp_path / "zero_byte.csv"
    data = ""
    csv_file.write_text(data, encoding="utf-8", newline="")
    with pytest.raises(ValueError):
        read_csv(csv_file)

# tests if a directory is passed instead of a csv file
def test_read_csv_directory(csv_dir: Path) -> None:
    with pytest.raises(IsADirectoryError):
        read_csv(csv_dir)





ARGS= ["name", "sample_csv", "expected_output"]
CASES = [
        (
            "default_happy_path",
            'id,name\n1,alice\n2,bob', 
            [["id", "name"],[["1", "alice"], ["2", "bob"]] ]
        ),
]
@pytest.mark.parametrize(ARGS, CASES, ids=[c[0] for c in CASES])
def test_read_csv(tmp_path:Path, name: str, sample_csv:str, expected_output: CsvOutput):
    csv_file = tmp_path / f"{name}.csv"
    csv_file.write_text(sample_csv, encoding="utf-8", newline="")
    
    res = read_csv(csv_file)
    assert [res.header, res.records] == expected_output
