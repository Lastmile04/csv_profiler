from datetime import date


def get_mean(values: list[float]) -> float:
    if not values:
        raise ValueError("Cannot calculate mean of an empty list")
    return sum(values) / len(values)


def get_median(values: list[float]) -> float:
    if not values:
        raise ValueError("Cannot calculate median of an empty list")
    sorted_vals = sorted(values)
    count = len(sorted_vals)
    mid = count // 2

    if count % 2 == 1:
        return sorted_vals[mid]
    return (sorted_vals[mid - 1] + sorted_vals[mid]) / 2.0


def get_non_numeric_stats(values: list[str]) -> tuple[int, str]:
    value_set = set(values)
    unique = len(value_set)

    values_dict: dict[str, int] = {}
    for value in values:
        values_dict[value] = values_dict.get(value, 0) + 1

    most_frequent = max(values_dict, key=lambda k: values_dict[k])

    return unique, most_frequent


def get_date_stats(values: list[str]) -> tuple[date, date]:
    valid_dates: list[date] = []
    for v in values:
        try:
            valid_dates.append(date.fromisoformat(v))
        except ValueError:
            continue

    if not valid_dates:
        raise ValueError(
            "No valid date string left after removing all the invalid ones"
        )

    return min(valid_dates), max(valid_dates)
