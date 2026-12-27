# src/csv_profiler/core/profile_csv
from csv_profiler.models.data_classes import DatasetStat, ParsedCsv


def get_dataset_stats(parsed_csv: ParsedCsv) -> DatasetStat:
    col_num = len(parsed_csv.headers)
    row_num = len(parsed_csv.records)

    if col_num == 0 or row_num == 0:
        raise ValueError("CSV must contain at least one header and one row")

    total_cells = row_num * col_num
    missing_cells = 0
    malformed_rows = 0

    for record in parsed_csv.records:
        if len(record) != col_num:
            malformed_rows += 1

        for cell in record[:col_num]:
            if str(cell).strip() == "":
                missing_cells += 1

    missing_percentage = (missing_cells / total_cells) * 100
    return DatasetStat(
        columns=col_num,
        rows=row_num,
        missing=f"{missing_cells}({missing_percentage:.2f}%)",
        malformed_row_count=malformed_rows,
    )
