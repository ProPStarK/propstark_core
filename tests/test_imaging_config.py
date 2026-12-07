from pathlib import Path

import yaml

from propstark_core.imaging_config import (
    load_imaging_config,
    resolve_source_line,
    safe_identifier,
)


def test_safe_identifier_and_override_resolution(tmp_path: Path) -> None:
    config_path = tmp_path / "imaging.yml"
    config_path.write_text(
        yaml.safe_dump(
            {
                "global": {"cell": "1arcsec", "weighting": "natural"},
                "sources": {"IC348-SE": {"imsize": [400, 400]}},
                "lines": {"NH3 (1,1)": {"channel_width": "0.2km/s"}},
                "source_lines": {"IC348-SE:NH3 (1,1)": {"imsize": [420, 400]}},
            }
        ),
        encoding="utf-8",
    )

    resolved = resolve_source_line(load_imaging_config(config_path), "IC348-SE", "NH3 (1,1)")

    assert safe_identifier("NH3 (1,1)") == "NH3_1_1"
    assert resolved["imsize"] == [420, 400]
    assert resolved["weighting"] == "natural"
    assert resolved["channel_width"] == "0.2km/s"


def test_safe_identifier_rejects_empty_value() -> None:
    try:
        safe_identifier("---")
    except ValueError as error:
        assert "Cannot create identifier" in str(error)
    else:
        raise AssertionError("Expected empty identifier to fail")
