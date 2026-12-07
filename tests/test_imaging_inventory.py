from pathlib import Path

from propstark_core.imaging_inventory import (
    InventoryError,
    require_measurement_sets,
    resolve_measurement_sets,
)


def test_resolve_measurement_sets_finds_nested_inputs(tmp_path: Path) -> None:
    session = tmp_path / "archive-1"
    ms = session / "calibrated" / "target.ms"
    ms.mkdir(parents=True)

    result = resolve_measurement_sets(["archive-1"], tmp_path)

    assert result == (ms,)


def test_require_measurement_sets_has_actionable_error() -> None:
    class EmptyInventory:
        source = "IC348-SE"
        line = "NH3 (1,1)"
        measurement_sets = ()

    try:
        require_measurement_sets(EmptyInventory())
    except InventoryError as error:
        assert "IC348-SE" in str(error)
        assert "NH3 (1,1)" in str(error)
    else:
        raise AssertionError("Expected missing Measurement Sets to fail")
