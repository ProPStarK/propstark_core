# ProPStarK Imaging Package — Coding-Agent Project Brief

## Project objective

Extend the existing `propstark_core` repository into a modular Python package for reproducible VLA + GBT imaging of the ProPStarK large program.

Repository: https://github.com/ProPStarK/propstark_core

The package will orchestrate imaging of calibrated VLA Measurement Sets using CASA 6.7, with Python data handling and validation based primarily on Astropy, SpectralCube, `casa-formats-io`, and `reproject`.

This document describes the agreed scope and milestones. Do not begin implementation until the coding agent has inspected the existing repository and the user's reference scripts. Do not replace or reorganize existing functionality unnecessarily.

## Agreed workflow and architecture

### Processing hierarchy

The spectral line is the main processing unit:

`Survey → Source → Line → Processing steps/products`

A source may contain multiple observing sessions and spectral windows. A spectral window may contain multiple lines. The package must associate the relevant calibrated data and spectral selection with each source-line run.

### Data inputs and calibration

- Data are downloaded manually from the NRAO archive.
- Automated archive retrieval is out of scope for the initial implementation; archive products are not currently available in the required automated form.
- The package accepts calibrated VLA Measurement Sets as input.
- The standard NRAO CASA calibration pipeline is run separately and is not managed by this package.
- Pipeline session directories and files are identified using the `Archive File` field in the repository's `sb_list.csv`.
- `sb_list.csv` is provided by the `propstark-core` package; resolve the packaged resource by default and allow a configuration override for testing.
- Use CASA 6.7 (modular installation) as the initial target. Make the CASA version/configuration easy to update for future releases.
- Keep `propstark_core` modular and usable in a regular Python environment where possible. CASA-dependent operations will be invoked from within the CASA Python session, accessing CASA functionality in that same session—not through a separate CASA process.

### Execution

- Support both workstation and MPE/MPCDF HPC execution.
- Use the same configuration and workflow in both environments.
- Production processing should support batch execution; individual source-line jobs should also be runnable interactively.
- Initial execution should work from a normal Python terminal; keep future Slurm support extensible but out of initial scope.
- Design for parallel processing across independent source-line jobs, subject to resource and CASA constraints.

### Configuration hierarchy

Use a readable configuration system (format to be selected during implementation, preferably YAML or TOML) with:

1. Global defaults.
2. Source-level imaging defaults, especially image geometry/size, since sources have different angular sizes.
3. Line-level defaults, including spectral setup and cleaning strategy.
4. Optional source-line overrides for exceptional cases.

Use filesystem-safe source and line identifiers in paths and filenames (for example, `NH3_11`), while retaining full scientific labels in configuration and manifests. Initial imaging defaults are 1 arcsec cells, natural weighting, and `parallel=True`; image dimensions are provided per source as pixel sizes. Pointing files in `pointings/` use `.pst` coordinates and can provide an initial footprint estimate using the spherical-mean phase center, pointing coordinates, and nominal 53.113 arcsec radius. Use a 20-pixel margin and prefer dimensions whose prime factors are only 2, 3, and 5. Provide this calculation as a reusable function for new `.pst` files. Initial estimates for every `.pst` file are stored in `pointings/imaging_geometry_initial.yaml`. Cleaning thresholds and iteration limits remain configurable pending review of the first data batch.

Avoid requiring a separate full configuration for every source-line pair.

### Spectral setup

Define defaults per line, with source-line overrides. Parameters should include, as applicable:

- Velocity definition and reference frame.
- Spectral channel width/resolution.
- Velocity range or channel selection.
- Relevant CASA spectral-imaging parameters.

Each source provides a `Vlsr`; default velocity ranges are defined relative to it. Custom ranges for a line or source-line must be supported. Channel width/resolution is defined per line by default, with source-line overrides. Output spectral reference frame is `LSRK`.

The final products are spectral image cubes. Additional products such as moment maps may be added later if required.

### Mosaic imaging and primary beam

- All VLA imaging is performed in mosaic mode.
- Account for mosaic geometry when defining image parameters and regridding GBT data.
- In mosaic mode, the CASA `.image` product is already primary-beam corrected. Do not apply a second primary-beam correction.
- Confirm the exact CASA 6.7 behavior and metadata in the test workflow.

## Imaging workflow

For each source and line:

1. Identify the calibrated VLA Measurement Sets and relevant spectral setup.
2. Determine/validate mosaic imaging geometry from source configuration.
3. Estimate or load the noise value.
4. Produce the dirty image and associated PSF.
5. Perform shallow Hogbom cleaning for mask/noise assessment where required.
6. Generate a clean mask.
7. Perform the configured clean imaging.
8. Prepare the corresponding GBT cube when short-spacing combination is requested.
9. Run selected short-spacing combination method(s).
10. Record products, parameters, status, and provenance in a structured manifest.

### Cleaning strategy

Cleaning selection is configuration-driven:

- NH3 (1,1): multiscale by default.
- Other lines: Hogbom by default.
- Line defaults may be overridden for specific source-line combinations.
- Hogbom and multiscale products should be generated according to configuration; do not assume every method is run for every line.

### Mask generation

Masks are explicit products and must be reproducible.

- For extended emission, derive the mask from the prepared single-dish data when appropriate.
- For lines without single-dish-based masks, start with a shallow Hogbom clean using a configurable 3σ or 5σ threshold.
- Derive a mask from that shallow clean and use it for deeper cleaning.
- Keep the mask-generation threshold separate from the final clean stopping threshold.
- Consider requiring spatial/spectral coherence in mask generation to reduce isolated noise detections; assess this during testing rather than hard-coding an unvalidated algorithm.
- Retain the CASA mask and export it as a FITS file.
- Record mask inputs, method, thresholds, and configuration in the manifest.

### Noise estimation

- Begin with a common RMS value for all sources as the initial/default estimate.
- After shallow cleaning, estimate an updated RMS for each source-line using line-free channels.
- Line-free channel ranges are provided explicitly for each source-line.
- Store the updated value so it is not recalculated on every run.
- Permit a manual RMS override.
- Record value, units, estimation method, line-free channel selection, and whether it was measured or overridden.
- Use the appropriate stored RMS in mask thresholds and cleaning thresholds.
- Define robust behavior for cases with limited line-free channels or widespread emission during implementation/testing.

If supplied line-free channels are inadequate or contain unexpected emission, continue with the common initial RMS and issue a warning.

## GBT short-spacing data

Existing scripts use GBT data from the GAS survey. The GBT cubes have not yet been regridded to the VLA mosaics.

The current reference scripts in `manual_scripts_ideas/` cover CASA imaging (`image_cubes.py`), spectral/spatial cube alignment and unit conversion (`handle_cubes_casa.py`), FITS-to-CASA import and mask creation (`import_sd_casa.py`), residual export (`export_residuals.py`), and GBT beam/PSF cube construction (`make_beam_cube.py`, `make_gauss_beam_cube.py`). The imaging example uses LSRK output, natural weighting, `parallel=True`, and multiscale scales `[0, 4, 12]`.

- Inspect and reuse the user's existing GBT preparation script.
- Implement a preparation function/stage that performs the required spatial and spectral alignment and unit conversion.
- Use Astropy, SpectralCube, `casa-formats-io`, and `reproject` where suitable.
- Preserve/record input beam, spectral axis, units, target geometry, and processing parameters.
- Store prepared cubes in the relevant source-line working directory.
- Avoid duplicating original GBT input cubes unnecessarily.
- Convert prepared GBT data to Jy/beam for feathering and Jy/pixel for the model-image approach.
- Match GBT inputs by names containing region and line. Multiple ProPStarK sources may intentionally reference the same GBT region image; represent this relationship explicitly in configuration and provenance.
- For combination, select only `<GAS region>_<line>_all_rebase3_trim.fits`; moment-0, RMS, sigma, and parameter-cube products are auxiliary products.
- Permit an explicit source-line GBT input-cube override; record whether the input was selected by override or by the default GAS filename.
- Maintain an explicit source-to-GAS-region mapping file/table because multiple ProPStarK sources may map to the same GAS region.
- The verified source-to-GAS mapping is stored in `pointings/propstark_to_gas_region.csv`.
- By default, Oph lettered sources map to GAS region `L1688`.

The reusable `.pst` geometry function should return or print estimates to the terminal only. It must not modify `imaging_geometry_initial.yaml`; the user will review and update that file manually.

### Short-spacing methods

The package must support the following methods as separate, selectable strategies:

1. `uvcombine` feathering, using the single-dish image as a model as appropriate and feathering at the end.
2. CASA model-image approach followed by feathering.
3. CASA `sdintimaging` (verify the exact CASA 6.7 task/API name and supported inputs; user has also referred to it as `sdintimage`).

Initially, run and compare all methods on the test cases. The production method should be configurable, potentially by source or line. The initial multiscale default is `[0, 4, 12]`; production scales will be reviewed later.

If GBT data are unavailable for a source-line, skip short-spacing methods and run the configured Hogbom and multiscale cleaning workflows only.

## Products and retention

Retain relevant CASA intermediate products for reproducibility and further analysis, including where generated:

- `.image`
- `.residual`
- `.model`
- `.psf`
- Other necessary CASA intermediate products and masks

FITS exports should be limited to:

- CASA `.image`
- CASA `.residual`
- Clean mask

Do not export every intermediate CASA product to FITS. Preserve the mosaic `.image` as CASA produces it; do not apply a second primary-beam correction.

## Validation metrics

For comparing short-spacing methods, use the user's established metrics:

- Peak line intensity.
- Peak integrated intensity map.
- Sum of integrated intensity within a defined region.

Compare the interferometric and combined products against GBT data to assess total-flux recovery. Define consistent regions, units, and handling of spatial/spectral alignment. Add other metrics only if they materially help diagnose the comparison.

Derive the comparison region from GBT coverage. Define peak line intensity as the maximum cube voxel, peak integrated intensity as the maximum moment-0 pixel, and the regional metric as the moment-0 sum over that region and the configured velocity range.

## Data layout proposal

Keep pipeline/calibration data separate from generated imaging products.

Suggested layout (adapt to repository conventions and existing data organization):

```text
data/
  vla_pipeline/                 # Existing pipeline output; do not modify
    <Archive File>/              # Directory named from Archive File in packaged sb_list.csv
      <Archive File>.ms          # Archive-provided Measurement Set
  gbt_original/                 # Original GAS/GBT products, organized by GAS region
    <GAS region>/
  imaging/
    <source>/
      <line>/
        config/
        manifest.yaml
        logs/
        dirty/
        clean/
        masks/
  gbt_prepared/
        combination/
        fits/
```

The directory names are a proposal, not a rigid requirement. Avoid copying large original datasets into each line directory. Store paths and provenance in the manifest. Use clear, stable naming conventions for source, line, method, and run/version. Resolve pipeline data under a configurable pipeline root, defaulting to `data/vla_pipeline/`, and fail clearly on zero or ambiguous matches.

## Manifest, logging, and reruns

Use a structured manifest (YAML or JSON) plus logs for each source-line run.

Record at least:

- Source and line identifiers.
- Input Measurement Sets and pipeline/archive identifiers.
- GBT input and prepared-data paths, if used.
- CASA version and relevant software versions.
- Configuration and source-line overrides.
- Noise estimate and provenance.
- Mask method, parameters, and output.
- Imaging/cleaning/combination methods and parameters.
- Product paths.
- Per-step status, timestamps, and errors.

Support restartability: skip valid completed steps and rerun failed or invalidated steps when inputs/configuration change. A completed step is valid only when manifest metadata matches current inputs, configuration, and software versions; file existence alone is insufficient.

## Initial end-to-end test cases

Use these two sources and three lines:

- Sources: IC348-SE and L1448.
- Lines: NH3 (1,1), NH3 (2,2), and CCS.

This yields six source-line test cases. Use them to validate the workflow, compare cleaning/masking behavior, test GBT preparation, and compare the short-spacing methods on representative compact and extended emission.

## Milestones and acceptance criteria

### Milestone 1 — Repository and reference-script review
Tasks:
- Inspect existing package structure, tests, CI, metadata, `sb_list.csv`, and current archive/survey modules.
- Review the user's GBT preparation and mask-generation scripts.
- Identify existing code that can be reused; document gaps and proposed module boundaries.

Acceptance:
- A short implementation map is agreed with the user.
- Existing functionality and repository conventions are preserved.

### Milestone 2 — Configuration and data inventory
Tasks:
- Implement survey/source/line configuration and override resolution.
- Resolve pipeline products from `Archive File` entries in `sb_list.csv`.
- Establish source/line working directories and naming conventions.
- Add input validation and data inventory.

Acceptance:
- A configured source-line job resolves its inputs and parameters deterministically.
- Missing or ambiguous inputs produce actionable errors.

### Milestone 3 — CASA 6.7 execution and basic mosaic imaging
Tasks:
- Implement CASA task wrappers in the modular package.
- Confirm same-session access to CASA in the modular CASA environment.
- Implement dirty mosaic image and PSF generation.
- Implement configured Hogbom clean and multiscale clean.
- Retain CASA products and export `.image` and `.residual` to FITS.

Acceptance:
- A test source-line produces expected dirty and clean products.
- CASA version and imaging parameters are recorded.
- No redundant primary-beam correction is applied.

### Milestone 4 — Noise estimation and mask workflow
Tasks:
- Implement common initial RMS and per-source-line update after shallow clean.
- Estimate updated RMS from configured line-free channels.
- Support stored RMS reuse and manual override.
- Implement configurable shallow Hogbom threshold (3σ/5σ).
- Generate masks from shallow clean or GBT data as configured.
- Save CASA mask and FITS mask.

Acceptance:
- Mask and RMS are reproducible from recorded inputs/configuration.
- Deep cleaning uses the stored/overridden source-line RMS and configured mask.

### Milestone 5 — GBT preparation
Tasks:
- Adapt the user's GBT script into a package function.
- Regrid spatially and spectrally to the mosaic/cube requirements.
- Convert units as required for combination.
- Validate beam, WCS, spectral alignment, units, and output data.

Acceptance:
- Prepared GBT cube is aligned and documented for a selected source-line.
- Original GBT data remain unchanged.

### Milestone 6 — Short-spacing combination
Tasks:
- Implement the three combination strategies as independent modules.
- Validate task/API details in CASA 6.7.
- Produce combination outputs and record all parameters.

Acceptance:
- Each method runs on selected test cases or reports a clear, documented limitation.
- Results can be compared consistently with the GBT data.

### Milestone 7 — Comparison and production configuration
Tasks:
- Implement comparison metrics: peak line, peak integrated intensity, and regional integrated-intensity sum.
- Define consistent comparison region and unit conventions.
- Compare methods on IC348-SE and L1448 across NH3 (1,1), NH3 (2,2), and CCS.
- Select/configure the production method based on results.

Acceptance:
- Comparison summary is reproducible and supports a documented method choice.

### Milestone 8 — HPC batch execution, logging, and restartability
Tasks:
- Add batch-friendly command/workflow entry points.
- Support independent source-line jobs and controlled parallelism.
- Implement manifest status, logs, dependency tracking, and rerun behavior.
- Test on workstation and HPC environments.

Acceptance:
- A failed source-line can be resumed without rerunning unrelated completed jobs.
- The same configuration works in both execution environments, subject to environment-specific paths/resources.

### Milestone 9 — Documentation and survey rollout
Tasks:
- Document installation/configuration, CASA setup, data layout, workflow, products, and troubleshooting.
- Provide example configurations for test sources and lines.
- Run a pilot and refine defaults before processing the full survey.

Acceptance:
- Another team member can configure and run a test source-line using the documentation.
- Production rollout has validated parameters and an auditable manifest.

## Coding-agent instructions

- Do not write a large monolithic pipeline.
- Keep CASA-specific tasks isolated behind a clear module/interface.
- Prefer small, testable functions and explicit data/configuration objects.
- Use dry-run/input-validation functionality where practical.
- Add unit tests for configuration, path resolution, manifest logic, and non-CASA utilities; add integration tests for CASA operations when an appropriate CASA environment is available.
- Do not invent imaging parameters that have not been agreed or validated. Represent unresolved values as configurable defaults and document them.
- First inspect the repository and reference scripts, then propose the implementation sequence and any essential clarifications before coding.
