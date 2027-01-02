from datetime import date, timedelta

import pytest
from tests.profile_builder import make_profile

from csv_profiler.core.header_analysis import get_header_analysis
from csv_profiler.models.data_classes import ColumnProfile, DataType, HeaderAnalysis

COL_AMOUNT = 2


@pytest.fixture()
def order_profile() -> ColumnProfile:
    return make_profile(
        "amount",
        inferred_type=DataType.NUMERIC,
        missing="0(0.00%)",
        possible_id=False,
        non_null_count=20,
    )


@pytest.fixture()
def order_records() -> list[str]:
    regions = ["north", "south", "east", "west"]
    start_date = date(2027, 1, 1)
    rows: list[list[str]] = []

    for i, amount in enumerate(range(1001, 1021)):
        rows.append(
            [
                f"ORD-{i:03d}",
                str(amount),
                regions[i % len(regions)],
                (start_date + timedelta(days=i)).isoformat(),
            ]
        )

    idx = COL_AMOUNT - 1
    return [row[idx] for row in rows]


def test_header_analysis(
    order_profile: ColumnProfile,
    order_records: list[str],
) -> None:
    got = get_header_analysis(order_profile, order_records)

    assert got == HeaderAnalysis(
        count=20,
        mean=1010.5,
        median=1010.5,
        mode="No repeated mode",
        minimum=1001,
        maximum=1020,
        h_range=19,
        h_sum=20210,
    )
