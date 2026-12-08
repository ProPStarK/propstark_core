"""Input inventory and Measurement Set resolution for imaging jobs."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .archive import load_observations_csv
from .imaging_config import ConfigurationError, safe_identifier


class InventoryError(ValueError):
    """Raised when imaging inputs are missing or ambiguous."""


@dataclass(frozen=True)
class SourceLineInventory:
    source: str
    line: str
    source_id: str
    line_id: str
    archive_files: tuple[str, ...]
    measurement_sets: tuple[Path, ...]


def resolve_measurement_sets(
    archive_files: list[str] | tuple[str, ...], pipeline_root: str | Path
) -> tuple[Path, ...]:
    """Find archive-provided Measurement Sets under their pipeline directories."""
    root = Path(pipeline_root)
    matches: list[Path] = []
    for archive_file in archive_files:
        session = root / archive_file
        measurement_set = session / f"{archive_file}.ms"
        if measurement_set.is_dir():
            matches.append(measurement_set)
    return tuple(dict.fromkeys(matches))


def inventory_source_line(
    source: str,
    line: str,
    pipeline_root: str | Path,
    *,
    observations_path: str | Path | None = None,
) -> SourceLineInventory:
    """Resolve a source-line's archive sessions and calibrated MS inputs."""
    observations = load_observations_csv(observations_path)
    if "Archive File" not in observations or "Source" not in observations:
        raise InventoryError("Observation metadata must contain Archive File and Source")
    rows = observations.loc[observations["Source"].eq(source), "Archive File"]
    archive_files = tuple(str(value) for value in rows.dropna().unique())
    if not archive_files:
        raise InventoryError(f"No archive files found for source {source!r}")
    measurement_sets = resolve_measurement_sets(archive_files, pipeline_root)
    return SourceLineInventory(
        source=source,
        line=line,
        source_id=safe_identifier(source),
        line_id=safe_identifier(line),
        archive_files=archive_files,
        measurement_sets=measurement_sets,
    )


def require_measurement_sets(inventory: SourceLineInventory) -> tuple[Path, ...]:
    """Return MS inputs or raise an actionable error."""
    if not inventory.measurement_sets:
        raise InventoryError(
            f"No calibrated Measurement Sets found for {inventory.source!r}/"
            f"{inventory.line!r} under the configured pipeline root"
        )
    return inventory.measurement_sets
