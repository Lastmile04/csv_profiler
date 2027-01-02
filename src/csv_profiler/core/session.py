from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from csv_profiler.core.header_summary import get_header_summary as _get_header_summary
from csv_profiler.core.load_csv import MAX_ROWS, load_csv
from csv_profiler.core.profile_column import get_column_stat, get_column_values
from csv_profiler.core.profile_csv import get_dataset_stats
from csv_profiler.models.data_classes import (
    ColumnProfile,
    CsvLoadResult,
    DatasetStat,
    HeaderAnalysis,
    NonNumericHeaderSummary,
    NumericHeaderSummary,
    ParsedCsv,
)


class HeaderAnalysisFn(Protocol):
    def __call__(
        self, profile: ColumnProfile, values: list[str]
    ) -> HeaderAnalysis: ...


@dataclass(frozen=True)
class ProfilerSession:
    loaded: CsvLoadResult
    analysis_fn: HeaderAnalysisFn | None = field(default=None, repr=False)
    dataset_stat: DatasetStat = field(init=False)
    profiles: tuple[ColumnProfile, ...] = field(init=False)

    def __post_init__(self) -> None:
        parsed = self.loaded.parsed
        if len(parsed.records) > MAX_ROWS:
            raise ValueError(f"Dataset exceeds v1 row limit ({MAX_ROWS} rows).")

        stat = get_dataset_stats(parsed)
        derived_profiles = tuple(get_column_stat(parsed))

        if len(derived_profiles) != len(parsed.headers):
            raise ValueError(
                f"Derived profile count ({len(derived_profiles)}) does not match "
                f"header count ({len(parsed.headers)})."
            )

        object.__setattr__(self, "dataset_stat", stat)
        object.__setattr__(self, "profiles", derived_profiles)

    @classmethod
    def from_path(
        cls,
        path: str,
        delimiter: str | None = None,
        analysis_fn: HeaderAnalysisFn | None = None,
    ) -> ProfilerSession:
        loaded = load_csv(path, delimiter=delimiter)
        return cls(loaded=loaded, analysis_fn=analysis_fn)

    @classmethod
    def from_parsed(
        cls,
        parsed: ParsedCsv,
        delimiter: str = ",",
        analysis_fn: HeaderAnalysisFn | None = None,
    ) -> ProfilerSession:
        return cls(
            loaded=CsvLoadResult(parsed=parsed, delimiter=delimiter),
            analysis_fn=analysis_fn,
        )

    @property
    def parsed(self) -> ParsedCsv:
        return self.loaded.parsed

    @property
    def headers(self) -> list[str]:
        return self.loaded.parsed.headers

    def _resolve_column(self, col_index: int) -> tuple[ColumnProfile, list[str]]:
        if isinstance(col_index, bool) or not isinstance(col_index, int):
            raise TypeError(f"col_index must be int, got {type(col_index).__name__}")

        headers = self.loaded.parsed.headers
        if col_index < 1 or col_index > len(headers):
            raise IndexError(
                f"Column index {col_index} out of range (expected 1..{len(headers)})."
            )

        idx = col_index - 1
        values = get_column_values(idx, self.loaded.parsed.records)
        return self.profiles[idx], values

    def get_header_summary(
        self, col_index: int
    ) -> NumericHeaderSummary | NonNumericHeaderSummary:
        profile, values = self._resolve_column(col_index)
        return _get_header_summary(profile, values)

    def get_header_analysis(self, col_index: int) -> HeaderAnalysis:
        if self.analysis_fn is None:
            raise NotImplementedError(
                "No header analysis function was provided to ProfilerSession."
            )
        profile, values = self._resolve_column(col_index)
        return self.analysis_fn(profile, values)
