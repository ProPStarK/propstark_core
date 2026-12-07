from pathlib import Path

from propstark_core.casa_imaging import export_casa_mask
from propstark_core.imaging_manifest import record_noise_mask, save_manifest


def test_record_and_save_noise_mask_manifest(tmp_path: Path) -> None:
    manifest = record_noise_mask(
        {"source": "IC348-SE"},
        rms={"value": 0.1, "units": "Jy/beam", "method": "line_free_channels"},
        mask_method="shallow_hogbom",
        mask_threshold=0.3,
        final_clean_threshold=0.2,
        mask_path=tmp_path / "mask.image",
        warnings=["example warning"],
    )
    path = save_manifest(tmp_path / "manifest.yaml", manifest)
    assert path.exists()
    assert manifest["mask"]["threshold"] == 0.3
    assert manifest["cleaning"]["final_threshold"] == 0.2


def test_export_casa_mask_uses_exportfits_callable(tmp_path: Path) -> None:
    calls = []

    def fake_exportfits(**kwargs):
        calls.append(kwargs)

    output = export_casa_mask(
        fake_exportfits, mask_image="clean.mask", output_path=tmp_path / "mask.fits"
    )
    assert output.name == "mask.fits"
    assert calls[0]["imagename"] == "clean.mask"
    assert calls[0]["overwrite"] is True
