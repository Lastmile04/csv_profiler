from pathlib import Path

import pytest

from csv_profiler.core import load_csv as load_csv_module
from csv_profiler.core.load_csv import load_csv
from csv_profiler.models.data_classes import ParsedCsv


def test_load_csv_missing_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_csv(tmp_path / "missing.csv")


def test_load_csv_accepts_uppercase_extension(tmp_path: Path) -> None:
    csv_file = tmp_path / "DATA.CSV"
    csv_file.write_text("id,name\n1,alice\n", encoding="utf-8", newline="")

    result = load_csv(csv_file)
    assert result.parsed == ParsedCsv(headers=["id", "name"], records=[["1", "alice"]])
    assert result.delimiter == ","


def test_load_csv_rejects_directory(tmp_path: Path) -> None:
    with pytest.raises(IsADirectoryError):
        load_csv(tmp_path)


@pytest.mark.parametrize(
    ("filename", "sample_csv"),
    [
        pytest.param("file_with_a_newline.csv", "\n", id="file_with_a_newline"),
        pytest.param("zero_bytes_file.csv", "", id="zero_bytes_file"),
        pytest.param(
            "wrong_extension.txt", "hey there's just text here", id="wrong_extension"
        ),
        pytest.param("whitespace_only.csv", "   \n\t\n", id="whitespace_only"),
    ],
)
def test_load_csv_rejects_invalid_inputs(
    tmp_path: Path, filename: str, sample_csv: str
) -> None:
    csv_file = tmp_path / filename
    csv_file.write_text(sample_csv, encoding="utf-8", newline="")

    with pytest.raises(ValueError):
        load_csv(csv_file)


def test_load_csv_rejects_rows_above_max_rows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(load_csv_module, "MAX_ROWS", 2)
    csv_file = tmp_path / "too_many_rows.csv"
    csv_file.write_text("id\n1\n2\n3\n", encoding="utf-8", newline="")

    with pytest.raises(ValueError, match="row limit"):
        load_csv(csv_file)


CONTRACT_RECORD_AND_HEADER_CASES = [
    pytest.param(
        "multiple_empty_fields",
        "a,b,c\n,,\n",
        ParsedCsv(headers=["a", "b", "c"], records=[["", "", ""]]),
        id="multiple_empty_fields",
    ),
    pytest.param(
        "whitespace_only_delimited_fields",
        "a,b,c\n , \t , \n",
        ParsedCsv(headers=["a", "b", "c"], records=[[" ", " \t ", " "]]),
        id="whitespace_only_delimited_fields",
    ),
    pytest.param(
        "fewer_columns_than_header",
        "id,name,role\n1\n2,bob\n",
        ParsedCsv(headers=["id", "name", "role"], records=[["1"], ["2", "bob"]]),
        id="fewer_columns_than_header",
    ),
    pytest.param(
        "more_columns_than_header",
        "id,name\n1,alice,extra\n2,bob,x,y\n",
        ParsedCsv(
            headers=["id", "name"],
            records=[["1", "alice", "extra"], ["2", "bob", "x", "y"]],
        ),
        id="more_columns_than_header",
    ),
    pytest.param(
        "duplicate_headers",
        "id,id\n1,2\n",
        ParsedCsv(headers=["id", "id"], records=[["1", "2"]]),
        id="duplicate_headers",
    ),
    pytest.param(
        "empty_header_names",
        "id,, name \n1,alice,admin\n",
        ParsedCsv(
            headers=["id", "", " name "],
            records=[["1", "alice", "admin"]],
        ),
        id="empty_header_names",
    ),
    pytest.param(
        "delimiter-only_row_before_header",
        ",,\nid,name\n",
        ParsedCsv(headers=["id", "name"], records=[]),
        id="delimiter-only_row_before_header",
    ),
    pytest.param(
        "whitespace-only_row_after_header",
        "id,name\n   \n1,alice\n",
        ParsedCsv(headers=["id", "name"], records=[["1", "alice"]]),
        id="whitespace-only_row_after_header",
    ),
    pytest.param(
        "quoted_field_containing_comma",
        'name,age\n"Alice, Smith",25\n',
        ParsedCsv(headers=["name", "age"], records=[["Alice, Smith", "25"]]),
        id="quoted_field_containing_comma",
    ),
    pytest.param(
        "escaped_double_quotes",
        'name,age\n"Alice ""Ace"" Smith",25\n',
        ParsedCsv(headers=["name", "age"], records=[['Alice "Ace" Smith', "25"]]),
        id="escaped_double_quotes",
    ),
    pytest.param(
        "quoted_field_containing_newline",
        'name,age\n"line one\nline two",25\n',
        ParsedCsv(headers=["name", "age"], records=[["line one\nline two", "25"]]),
        id="quoted_field_containing_newline",
    ),
]


@pytest.mark.parametrize(
    ("name", "sample_csv", "expected_output"),
    CONTRACT_RECORD_AND_HEADER_CASES,
)
def test_load_csv_contract_preserves_structure(
    tmp_path: Path, name: str, sample_csv: str, expected_output: ParsedCsv
) -> None:
    csv_file = tmp_path / f"{name}.csv"
    csv_file.write_text(sample_csv, encoding="utf-8", newline="")

    result = load_csv(csv_file)
    assert result.parsed == expected_output
    assert result.delimiter == ","
