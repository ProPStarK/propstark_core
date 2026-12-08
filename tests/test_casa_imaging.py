from pathlib import Path

import pytest

from propstark_core.casa_imaging import (
    CasaImagingError,
    TcleanConfig,
    build_tclean_kwargs,
    casa_version,
    export_image_products,
    run_tclean,
)


def test_tclean_defaults_match_project_decisions() -> None:
    kwargs = build_tclean_kwargs(
        TcleanConfig(imsize=(400, 360), phasecenter="J2000 03:00:00 +30:00:00")
    )
    assert kwargs["gridder"] == "mosaic"
    assert kwargs["weighting"] == "natural"
    assert kwargs["parallel"] is True
    assert kwargs["outframe"] == "LSRK"
    assert kwargs["scales"] == [0, 4, 12]


def test_casa_version_reads_same_session_tools() -> None:
    class FakeCasaTools:
        class ctsys:
            @staticmethod
            def version():
                return [6, 7, 6, 14]

    assert casa_version(FakeCasaTools) == "6.7.6.14"


def test_tclean_rejects_non_lsrk() -> None:
    with pytest.raises(CasaImagingError, match="LSRK"):
        build_tclean_kwargs(
            TcleanConfig(imsize=(10, 10), outframe="LSRD")
        )


def test_run_tclean_uses_same_session_callable() -> None:
    calls = []

    def fake_tclean(**kwargs):
        calls.append(kwargs)
        return {"ok": True}

    result = run_tclean(
        fake_tclean,
        vis=[Path("a.ms"), Path("b.ms")],
        imagename="out/test",
        config=TcleanConfig(imsize=(10, 10)),
    )

    assert result == {"ok": True}
    assert calls[0]["vis"] == ["a.ms", "b.ms"]
    assert calls[0]["imagename"] == "out/test"


def test_export_image_products_limits_fits_exports(tmp_path: Path) -> None:
    calls = []

    def fake_exportfits(**kwargs):
        calls.append(kwargs)

    products = export_image_products(
        fake_exportfits, imagename="clean/source", output_directory=tmp_path
    )

    assert set(products) == {"image", "residual"}
    assert len(calls) == 2
    assert all(call["overwrite"] for call in calls)
