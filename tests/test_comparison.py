import numpy as np
import pytest

from propstark_core.comparison import ComparisonError, compare_to_gbt, compute_metrics


def test_compute_metrics_uses_common_region_and_channel_width() -> None:
    cube = np.array([[[1.0, 2.0], [0.0, 1.0]], [[3.0, 1.0], [2.0, 0.0]]])
    metrics = compute_metrics(cube, channel_width=0.5, region=np.array([[True, False], [True, False]]), units="Jy/beam")
    assert metrics["peak_line_intensity"] == 3.0
    assert metrics["peak_integrated_intensity"] == 2.0
    assert metrics["regional_integrated_sum"] == 3.0
    assert metrics["region_pixels"] == 2


def test_compare_to_gbt_returns_recovery_ratios() -> None:
    product = np.ones((2, 2, 2)) * 2
    gbt = np.ones((2, 2, 2))
    result = compare_to_gbt(product, gbt, channel_width=1.0, region=np.ones((2, 2), dtype=bool), units="Jy/beam")
    assert result["ratio_to_gbt"]["regional_integrated_sum"] == pytest.approx(2.0)


def test_comparison_rejects_mismatched_shapes() -> None:
    with pytest.raises(ComparisonError, match="identical shapes"):
        compare_to_gbt(np.ones((2, 2, 2)), np.ones((3, 2, 2)), channel_width=1.0, region=np.ones((2, 2), dtype=bool), units="Jy/beam")
