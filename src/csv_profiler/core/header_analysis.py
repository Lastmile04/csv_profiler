import math

from csv_profiler.core.profile_column import filter_missing_values, get_column_values
from csv_profiler.core.stats import (
    get_date_stats,
    get_mean,
    get_median,
    get_non_numeric_stats,
)
from csv_profiler.models.data_classes import (
    ColumnProfile,
    DataType,
    NonNumericHeaderSummary,
    NumericHeaderSummary,
)


def _parse_valid_floats(values: list[str]) -> list[float]:
    valid_floats: list[float] = []
    for v in values:
        try:
            num = float(v)
            # Exclude NaN and infinities so they don't break mean/median math
            if math.isfinite(num):
                valid_floats.append(num)
        except (ValueError, TypeError):
            continue

    if not valid_floats:
        raise ValueError("No valid float values remaining after filtering")

    return valid_floats


def get_numeric_summary(
    profile: ColumnProfile, values: list[str]
) -> NumericHeaderSummary:
    numeric_values = _parse_valid_floats(values)

    return NumericHeaderSummary(
        valid_N=profile.non_null_count,
        missing=profile.missing,
        mean=get_mean(numeric_values),
        median=get_median(numeric_values),
    )


def _effective_type(profile: ColumnProfile) -> DataType:
    if profile.user_selected_type not in (None, DataType.IGNORE):
        return profile.user_selected_type
    return profile.inferred_type


def get_non_numeric_summary(
    profile: ColumnProfile,
    values: list[str],
) -> NonNumericHeaderSummary:

    if _effective_type(profile) is DataType.DATE:
        earliest, latest = get_date_stats(values)
        return NonNumericHeaderSummary(
            valid_N=profile.non_null_count,
            missing=profile.missing,
            earliest=earliest,
            latest=latest,
        )
    else:
        unique, most_frequent = get_non_numeric_stats(values)
        return NonNumericHeaderSummary(
            valid_N=profile.non_null_count,
            missing=profile.missing,
            unique=unique,
            most_frequent=most_frequent,
        )


def get_header_summary(
    user_header_idx: int,
    profile_list: list[ColumnProfile],
    records: list[list[str]],
) -> NumericHeaderSummary | NonNumericHeaderSummary:
    if user_header_idx < 1 or user_header_idx > len(profile_list):
        raise IndexError(
            f"Column index {user_header_idx} out of range (1..{len(profile_list)})"
        )

    header_idx = user_header_idx - 1
    header_profile = profile_list[header_idx]

    raw_header_values = get_column_values(header_idx, records)
    filtered_values = filter_missing_values(raw_header_values)

    if _effective_type(header_profile) is DataType.NUMERIC:
        return get_numeric_summary(header_profile, filtered_values)

    return get_non_numeric_summary(header_profile, filtered_values)
