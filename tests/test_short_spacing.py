from pathlib import Path

import pytest

from propstark_core.short_spacing import (
    CombinationInputs,
    ShortSpacingError,
    run_model_feather,
    run_sdintimaging,
    run_uvcombine,
)


def inputs(units="Jy/beam") -> CombinationInputs:
    return CombinationInputs(Path("int.image"), Path("gbt.image"), Path("out.image"), units, "90arcsec")


def test_uvcombine_strategy_passes_explicit_inputs() -> None:
    calls = []
    result = run_uvcombine(lambda **kwargs: calls.append(kwargs) or "ok", inputs=inputs(), sdfactor=1.0)
    assert result == "ok"
    assert calls[0]["single_dish"] == "gbt.image"
    assert calls[0]["sdfactor"] == 1.0


def test_model_feather_runs_tclean_then_feather() -> None:
    calls = []

    def fake_tclean(**kwargs):
        calls.append(("tclean", kwargs))

    def fake_feather(**kwargs):
        calls.append(("feather", kwargs))

    run_model_feather(fake_tclean, fake_feather, vis=Path("x.ms"), model_image=Path("model.image"), inputs=inputs("Jy/pixel"), tclean_parameters={})
    assert [call[0] for call in calls] == ["tclean", "feather"]


def test_sdintimaging_requires_jy_per_pixel() -> None:
    with pytest.raises(ShortSpacingError, match="Jy/pixel"):
        run_sdintimaging(lambda **kwargs: None, vis=Path("x.ms"), inputs=inputs(), parameters={})
    run_sdintimaging(lambda **kwargs: kwargs, vis=Path("x.ms"), inputs=inputs("Jy/pixel"), parameters={})
