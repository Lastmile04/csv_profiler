from __future__ import annotations

from collections import Counter

from csv_profiler.core.profile_column import coerce_numeric, filter_missing_values
from csv_profiler.core.stats import get_mean, get_median
from csv_profiler.models.data_classes import ColumnProfile, HeaderAnalysis


def _numeric_mode(values: list[float]) -> str | int | float:
    counts = Counter(values)
    top_count = max(counts.values())
    modes = [val for val, cnt in counts.items() if cnt == top_count]
    if len(modes) != 1 or top_count < 2:
        return "No repeated mode"
    mode_val = modes[0]
    return int(mode_val) if mode_val.is_integer() else mode_val


def get_header_analysis(
    profile: ColumnProfile,
    values: list[str],
) -> HeaderAnalysis:
    cleaned = filter_missing_values(values)
    numeric_values, invalid = coerce_numeric(cleaned)

    if not numeric_values:
        raise ValueError(
            f"No valid numeric values found for column {profile.name!r} "
            f"(invalid={invalid})."
        )

    minimum = min(numeric_values)
    maximum = max(numeric_values)
    total = sum(numeric_values)
    span = maximum - minimum

    return HeaderAnalysis(
        count=len(numeric_values),
        mean=get_mean(numeric_values),
        median=get_median(numeric_values),
        mode=_numeric_mode(numeric_values),
        minimum=int(minimum) if minimum.is_integer() else minimum,
        maximum=int(maximum) if maximum.is_integer() else maximum,
        h_range=int(span) if span.is_integer() else span,
        h_sum=int(total) if total.is_integer() else total,
    )
