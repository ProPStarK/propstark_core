"""Analysis and display helpers for the ProPStarK program."""

from importlib.metadata import PackageNotFoundError, version

from .archive import list_observations, load_observations_csv, query_proposal_id
from .imaging_config import (
    ConfigurationError,
    load_imaging_config,
    resolve_source_line,
    safe_identifier,
)
from .casa_imaging import (
    CasaImagingError,
    TcleanConfig,
    build_tclean_kwargs,
    casa_version,
    export_casa_mask,
    export_image_products,
    run_tclean,
)
from .imaging_inventory import (
    InventoryError,
    SourceLineInventory,
    inventory_source_line,
    require_measurement_sets,
)
from .noise_mask import (
    NoiseMaskWarning,
    clean_threshold,
    estimate_rms,
    export_mask_fits,
    generate_mask,
)
from .imaging_manifest import load_manifest, record_noise_mask, save_manifest
from .gbt_preparation import (
    GbtPreparationConfig,
    GbtPreparationError,
    convert_brightness_unit,
    find_gbt_combination_cube,
    prepare_gbt_cube,
    resolve_gbt_input,
    validate_prepared_cube,
)
from .short_spacing import (
    CombinationInputs,
    ShortSpacingError,
    run_model_feather,
    run_sdintimaging,
    run_uvcombine,
    validate_combination_inputs,
)
from .comparison import ComparisonError, compare_to_gbt, compute_metrics, moment0
from .workflow import (
    configure_job_logger,
    fingerprint,
    record_step,
    run_source_line_jobs,
    step_is_valid,
)
from .pointings import (
    estimate_imaging_geometry,
    plot_pointings,
    pst_to_ds9_fk5_regions,
)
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
    "ConfigurationError",
    "GbtPreparationConfig",
    "GbtPreparationError",
    "CombinationInputs",
    "ComparisonError",
    "ShortSpacingError",
    "CasaImagingError",
    "NoiseMaskWarning",
    "casa_version",
    "estimate_imaging_geometry",
    "InventoryError",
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
    "SourceLineInventory",
    "TcleanConfig",
    "plot_pointings",
    "pst_to_ds9_fk5_regions",
    "query_proposal_id",
    "inventory_source_line",
    "load_imaging_config",
    "require_measurement_sets",
    "resolve_source_line",
    "safe_identifier",
    "build_tclean_kwargs",
    "clean_threshold",
    "estimate_rms",
    "export_mask_fits",
    "export_casa_mask",
    "generate_mask",
    "convert_brightness_unit",
    "find_gbt_combination_cube",
    "prepare_gbt_cube",
    "resolve_gbt_input",
    "validate_prepared_cube",
    "run_model_feather",
    "run_sdintimaging",
    "run_uvcombine",
    "validate_combination_inputs",
    "compare_to_gbt",
    "compute_metrics",
    "moment0",
    "configure_job_logger",
    "fingerprint",
    "record_step",
    "run_source_line_jobs",
    "step_is_valid",
    "export_image_products",
    "run_tclean",
    "load_manifest",
    "record_noise_mask",
    "save_manifest",
    "select_semester_columns",
    "survey_progress_dataframe",
]

try:
    __version__ = version("propstark-core")
except PackageNotFoundError:
    from ._version import __version__
