# ProPStarK imaging implementation map

## M1 review summary

- Existing survey/archive metadata and packaged `sb_list.csv` remain unchanged.
- CASA-specific operations should live behind a dedicated imaging/CASA interface; CASA is an external runtime and is not added as a normal Python dependency.
- Configuration, source-line inventory, manifests, and rerun logic should be regular-Python modules.
- Pointing geometry utilities belong with the existing `propstark_core.pointings` module.
- GBT preparation should adapt the scripts in `manual_scripts_ideas/`, especially `handle_cubes_casa.py`, `import_sd_casa.py`, and the beam-cube scripts.
- Imaging defaults from `image_cubes.py`: mosaic gridder, natural weighting, `parallel=True`, LSRK output, and multiscale scales `[0, 4, 12]`.
- `casa_imaging.py` provides same-session task adapters without importing CASA in regular Python; CASA 6.7 supplies the task callables at runtime.
- `noise_mask.py` provides regular-Python RMS, threshold, Boolean-mask, and FITS-mask utilities; persistence and CASA mask integration belong in the manifest/workflow layers.
- `gbt_preparation.py` provides the GBT preparation orchestration and metadata/unit validation; SpectralCube/reproject/CASA-specific operations are injected as adapters.
- `short_spacing.py` isolates uvcombine, model-image feathering, and CASA `sdintimaging` strategies with method-specific unit validation.
- `comparison.py` computes the agreed peak, moment-0, regional-sum, and GBT-recovery metrics with shape and region validation.
- `workflow.py` provides local source-line batch execution, logging, and manifest fingerprint checks; scheduler-specific parallelism remains future work.
- Product export and retention should adapt `export_residuals.py` without retaining shell-based deletion as package behavior.

## Proposed module boundaries

1. `config`: layered global/source/line/source-line configuration and safe identifiers.
2. `inventory`: packaged or overridden `sb_list.csv`, pipeline-root resolution, and input validation.
3. `geometry`: source image dimensions, `.pst` estimates, spectral setup, and LSRK metadata.
4. `casa`: same-session CASA task adapters for imaging and combination.
5. `gbt`: spatial/spectral regridding, unit conversion, beam handling, and masks.
6. `manifest`: structured provenance, step status, invalidation, and reruns.
7. `comparison`: validation metrics and method comparisons.

## M1 gaps and follow-up

- CASA 6.7 task signatures and exact short-spacing inputs still require validation in a CASA environment.
- Cleaning thresholds and iteration limits remain data-dependent.
- The six source-line test cases require accessible calibrated VLA Measurement Sets and GBT cubes.
- Local test dependencies are not installed in the current environment; install the declared project/test dependencies before running the test suite.
