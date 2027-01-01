# load csv gives you delimiter and pasredCsv that contains headers and records 
# profile csv gives you dataset stat csv level basic summary
# column profile gives you basic information about a column in csv
# Header summary gives you a basic summary of a particular header/column
# header analysis gives you a deeper analysis of a header 

# from pathlib import Path
#
# from csv_profiler.core.header_analysis import get_header_summary
# from csv_profiler.core.load_csv import load_csv
# from csv_profiler.core.profile_column import get_column_stat, filter_missing_values
# from csv_profiler.core.profile_csv import get_dataset_stats
# from csv_profiler.detection.delimiter import DELIMITER_LABELS
#
#
# def get_csv_path()->tuple[Path, str]:
#     return (Path(""), ",")
#
# def get_user_index()->int:
#     return 0
#
# def main():
#     path, delimiter = get_csv_path()
#     loaded_csv = load_csv(path, delimiter)
#     parsed_csv = loaded_csv.parsed
#     csv_profile = get_dataset_stats(parsed_csv)
#     column_stat_list = get_column_stat(parsed_csv) # raw value list 
#     filtered_list = filter_missing_values(column_stat_list)
#     header_summary = get_header_summary(get_user_index(),filtered_list, parsed_csv.records)

