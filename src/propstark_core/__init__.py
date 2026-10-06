"""Analysis and display helpers for the ProPStarK program."""

from importlib.metadata import PackageNotFoundError, version

from .archive import list_observations, load_observations_csv, query_proposal_id
from .pointings import plot_pointings, pst_to_ds9_fk5_regions
from .survey import (
    REGION_DISTANCES,
    SEMESTER_START_DATES,
    SEMESTERS,
    SOURCE_SB_MAPPINGS,
    assign_source_and_semester,
    compute_cumulative_observed_time,
    extract_sb_id,
    get_planned_observations,
    get_region_distance,
    get_semester_from_date,
    get_source_from_archive_file,
    load_sessions,
    planned_obs,
    planned_observations_dataframe,
    select_semester_columns,
    survey_progress_dataframe,
)

__all__ = [
    "REGION_DISTANCES",
    "SEMESTERS",
    "SEMESTER_START_DATES",
    "SOURCE_SB_MAPPINGS",
    "assign_source_and_semester",
    "compute_cumulative_observed_time",
    "extract_sb_id",
    "get_planned_observations",
    "get_region_distance",
    "get_semester_from_date",
    "get_source_from_archive_file",
    "list_observations",
    "load_observations_csv",
    "load_sessions",
    "planned_obs",
    "planned_observations_dataframe",
    "plot_pointings",
    "pst_to_ds9_fk5_regions",
    "query_proposal_id",
    "select_semester_columns",
    "survey_progress_dataframe",
]

try:
    __version__ = version("propstark-core")
except PackageNotFoundError:
    # package is not installed
    pass
