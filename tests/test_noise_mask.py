import numpy as np
import pytest

from propstark_core.noise_mask import (
    NoiseMaskWarning,
    clean_threshold,
    estimate_rms,
    generate_mask,
)


def test_estimate_rms_records_explicit_channels() -> None:
    cube = np.zeros((4, 2, 2), dtype=float)
    cube[1] = [[1, -1], [1, -1]]
    result = estimate_rms(cube, [1], initial_rms=3.0)
    assert result["channels"] == [1]
    assert result["method"] == "line_free_channels"
    assert result["value"] == pytest.approx(1.0)


def test_estimate_rms_warns_and_falls_back() -> None:
    with pytest.warns(NoiseMaskWarning, match="initial RMS"):
        result = estimate_rms(np.full((2, 2, 2), np.nan), [0], initial_rms=3.0)
    assert result["value"] == 3.0
    assert result["used_fallback"] is True


def test_manual_rms_override_takes_precedence() -> None:
    result = estimate_rms(np.zeros((1, 1, 1)), [0], initial_rms=3.0, manual_override=1.5)
    assert result["value"] == 1.5
    assert result["method"] == "manual_override"


def test_threshold_and_mask_are_separate() -> None:
    assert clean_threshold(2.0, 3.0) == 6.0
    mask = generate_mask(np.array([[[1.0, 7.0], [-8.0, np.nan]]]), 6.0)
    np.testing.assert_array_equal(mask, [[[False, True], [True, False]]])
