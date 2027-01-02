from csv_profiler.models.data_classes import ColumnProfile, DataType


def make_profile(
    name: str,
    *,
    inferred_type: DataType,
    user_selected_type: DataType | None = None,
    missing: str = "0(0.00%)",
    possible_id: bool = False,
    non_null_count: int = 5,
) -> ColumnProfile:

    return ColumnProfile(
        name=name,
        inferred_type=inferred_type,
        user_selected_type=user_selected_type,
        missing=missing,
        possible_id=possible_id,
        non_null_count=non_null_count,
    )
