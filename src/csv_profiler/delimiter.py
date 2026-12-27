import csv

DELIMITER_LABELS: dict[str, str] = {
    ",": "comma",
    "\t": "tab",
    ";": "semicolon",
    "|": "pipe",
}


# helper function for a row with just whitespace
def is_empty_row(row: list[str]) -> bool:
    return len(row) == 0 or (len(row) == 1 and row[0].strip() == "")


# helper to detect the delimiter
def detect_delimiter(
    file_obj, sample_bytes: int = 8192, candidates: str = ",;\t|", fallback: str = ","
) -> str:
    sample = file_obj.read(sample_bytes)
    file_obj.seek(0)

    if not sample.strip():
        return fallback

    try:
        return csv.Sniffer().sniff(sample, delimiters=candidates).delimiter
    except csv.Error:
        return fallback
