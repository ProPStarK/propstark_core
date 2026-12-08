"""Configuration loading and source-line override resolution."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import re
from typing import Any

import yaml


class ConfigurationError(ValueError):
    """Raised when imaging configuration is missing or malformed."""


def safe_identifier(value: str) -> str:
    """Return a stable filesystem-safe identifier."""
    result = re.sub(r"_+", "_", "".join(
        char if char.isalnum() else "_" for char in value
    )).strip("_")
    if not result:
        raise ConfigurationError(f"Cannot create identifier from {value!r}")
    return result


def load_imaging_config(path: str | Path) -> dict[str, Any]:
    """Load and minimally validate a YAML imaging configuration."""
    config_path = Path(path)
    with config_path.open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    if not isinstance(config, dict):
        raise ConfigurationError("Top-level imaging configuration must be a mapping")
    for key in ("global", "sources", "lines", "source_lines"):
        if key in config and not isinstance(config[key], dict):
            raise ConfigurationError(f"Configuration section {key!r} must be a mapping")
    return config


def resolve_source_line(
    config: dict[str, Any], source: str, line: str
) -> dict[str, Any]:
    """Resolve global, source, line, and source-line settings deterministically."""
    result: dict[str, Any] = deepcopy(config.get("global", {}))
    source_config = config.get("sources", {}).get(source, {})
    line_config = config.get("lines", {}).get(line, {})
    override_key = f"{source}:{line}"
    override = config.get("source_lines", {}).get(override_key, {})
    for section in (source_config, line_config, override):
        if not isinstance(section, dict):
            raise ConfigurationError(f"Settings for {source!r}/{line!r} must be mappings")
        result.update(deepcopy(section))
    result["source"] = source
    result["line"] = line
    result["source_id"] = safe_identifier(source)
    result["line_id"] = safe_identifier(line)
    return result
