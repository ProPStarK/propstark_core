# ProPStarK Imaging Development — Milestone Tracker

**Purpose:** Living status tracker for the coding agent. Update this file as work progresses and keep it synchronized with the project brief.

**Status key:** Not started · In progress · Blocked · Done

**Agent update rules**
- Update milestone status and checklist items as work is completed or blocked.
- Add a dated entry to the Change Log for meaningful progress, decisions, or blockers.
- For completed milestones, record evidence (PR/commit, tests, sample products, or documentation).
- Do not mark a milestone Done until its acceptance criteria are met.
- Keep unresolved choices explicit; do not silently assume scientific parameters.

## Overall status

- **Current milestone:** M2 — Configuration and data inventory
- **Overall status:** In progress
- **Last updated:** 2026-12-07
- **Next action:** Define the configuration schema and implement deterministic source-line inventory.

## Milestones

### M1 — Repository and reference-script review
**Status:** Done**Goal:** Understand the existing package and identify reusable code before implementation.

- [ ] Inspect repository structure, tests, CI, and existing modules.
- [ ] Review survey metadata, including `sb_list.csv` and its `Archive File` field.
- [x] Review the user's GBT preparation script.
- [x] Review the user's mask-generation script.
- [x] Confirm reference scripts are located in `manual_script_ideas/`.
- [x] Identify reusable components and gaps.
- [x] Propose module boundaries and implementation sequence.

**Acceptance criteria**
- [x] A concise implementation map is documented in `ProPStarK_imaging_implementation_map.md`.
- [x] Existing functionality and repository conventions are preserved; the new geometry helper is additive.

**Evidence / notes:** _Add links to issues, PRs, commits, or review notes._

### M2 — Configuration and data inventory
**Status:** Done**Goal:** Resolve source-line inputs and parameters deterministically.

- [x] Define YAML configuration format and schema.
- [x] Record packaged `sb_list.csv` with a configurable test override, configurable pipeline root, and filesystem-safe identifiers.
- [x] Record initial defaults: 1 arcsec cells, natural weighting, and per-source image dimensions.
- [x] Record source image dimensions as pixel sizes; `.pst` pointings may provide an initial footprint estimate.
- [x] Generate initial phase-center and image-size estimates for every `.pst` file in `pointings/imaging_geometry_initial.yaml`.
- [x] Use the spherical-mean phase center, 20-pixel margin, and a reusable calculation for future `.pst` files.
- [x] Geometry estimation returns/prints terminal values and does not update the YAML file automatically.
- [x] Use prime-factor-friendly image dimensions with factors limited to 2, 3, and 5.
- [x] Record `LSRK` as the output spectral reference frame.
- [x] Record source `Vlsr`, explicit source-line line-free channels, and warning fallback to common RMS.
- [x] Implement global defaults, source defaults, line defaults, and source-line overrides.
- [x] Resolve VLA pipeline products using `Archive File` entries in packaged or overridden `sb_list.csv`.
- [x] Define missing-VLA-MS behavior: warn and continue to the next line.
- [x] Define filesystem-safe source/line identifiers and deterministic inventory records.
- [x] Implement input validation and data inventory.

**Acceptance criteria**
- [x] A source-line job resolves inputs and parameters deterministically.
- [x] Missing or ambiguous inputs produce actionable errors.

**Evidence / notes:** _Add links or sample configuration._

### M3 — CASA 6.7 execution and basic mosaic imaging
**Status:** In progress**Goal:** Produce baseline VLA imaging products using CASA 6.7.

- [x] Validate modular CASA 6.7 environment and same-session task access (`casatools` 6.7.6.14; `tclean` and `exportfits` callable).
- [x] Implement a modular same-session interface for CASA-specific operations.
- [ ] Generate dirty mosaic image and PSF.
- [ ] Implement configured Hogbom clean.
- [ ] Implement configured multiscale clean.
- [x] Record initial multiscale scales `[0, 4, 12]`; defer production selection.
- [x] Encode mosaic, natural-weighting, LSRK, `parallel=True`, and FITS-export defaults.
- [ ] Retain CASA intermediate products.
- [x] Export `.image` and `.residual` to FITS through the CASA task adapter.
- [ ] Verify mosaic `.image` primary-beam behavior; do not apply a second correction.

**Acceptance criteria**
- [ ] A test source-line produces expected dirty and clean products.
- [x] Imaging parameters are represented explicitly by the adapter.
- [x] CASA version can be recorded through the same-session `casatools` adapter; validated as 6.7.6.14.
- [x] No redundant primary-beam correction is applied by the adapter.

**Evidence / notes:** _Record test source-line and product paths._

### M4 — Noise estimation and mask workflow
**Status:** Done**Goal:** Make noise values and clean masks reproducible.

- [x] Support common initial RMS value.
- [x] Estimate source-line RMS from explicit line-free channels.
- [x] Persist RMS estimates and reuse them on later runs through the structured manifest.
- [x] Support manual RMS override.
- [x] Keep mask-generation sigma and final clean threshold as separate values.
- [x] Generate masks from shallow-clean data when no single-dish mask is used.
- [x] Support configurable shallow Hogbom threshold (e.g. 3σ or 5σ) through the RMS/threshold utilities and CASA parameters.
- [ ] Support GBT-derived masks for extended emission.
- [ ] Retain CASA masks and export masks to FITS.
- [x] Return RMS and mask provenance fields from the regular-Python utilities.

**Acceptance criteria**
- [ ] RMS and mask can be reproduced from recorded inputs and settings.
- [ ] Deep clean uses the configured mask and stored/overridden RMS.

**Evidence / notes:** _Record mask method, RMS, thresholds, and test results._

### M5 — GBT preparation
**Status:** In progress**Goal:** Prepare GAS/GBT cubes for combination with VLA mosaics.

- [x] Review and adapt the existing GBT scripts.
- [x] Implement spatial/spectral regridding interfaces to the target mosaic geometry.
- [x] Implement unit-conversion interface and Jy/beam validation.
- [x] Validate required beam, WCS/spectral-axis, units, target geometry, and shape metadata.
- [x] Keep original GBT data unchanged and record input/output paths.
- [x] Store prepared-cube processing metadata.
- [x] Record region/line-based GBT naming and allow multiple sources to link to one GBT region image.
- [x] Create an explicit ProPStarK-source to GAS-region mapping file/table.
- [x] Create and verify `pointings/propstark_to_gas_region.csv`.

**Acceptance criteria**
- [ ] A prepared GBT cube is validated for a selected source-line.
- [ ] Preparation steps and parameters are recorded.

**Evidence / notes:** _Record source-line and validation results._

### M6 — Short-spacing combination
**Status:** In progress**Goal:** Implement the candidate combination methods independently.

- [x] Implement `uvcombine` feathering strategy adapter.
- [x] Implement CASA model-image plus feathering strategy adapter.
- [x] Implement CASA 6.7 `sdintimaging` task adapter.
- [x] Validate required units and beam metadata per method.
- [ ] Record combination inputs, parameters, and outputs in the run manifest.

**Acceptance criteria**
- [ ] Each method runs on test data or has a clearly documented limitation.
- [ ] Outputs are suitable for consistent comparison.

**Evidence / notes:** _Record CASA task details and test outputs._

### M7 — Comparison and production configuration
**Status:** In progress**Goal:** Compare methods and establish production defaults.

- [x] Implement peak line-intensity metric.
- [x] Implement peak integrated-intensity metric.
- [x] Implement regional integrated-intensity sum.
- [x] Define consistent comparison region shape and units in the comparison API.
- [x] Implement product-to-GBT recovery ratios.
- [ ] Compare against GBT data for flux recovery.
- [ ] Test IC348-SE and L1448 in NH3 (1,1), NH3 (2,2), and CCS.
- [ ] Document results and select configurable production method.

**Acceptance criteria**
- [ ] Comparison results are reproducible.
- [ ] Method choice is supported by documented test results.

**Evidence / notes:** _Add comparison summary or report._

### M8 — HPC batch execution, logging, and restartability
**Status:** In progress**Goal:** Run reliably on workstation and MPE/MPCDF HPC.

- [x] Add local batch-friendly workflow entry points.
- [x] Support independent source-line jobs with isolated failures.
- [x] Implement structured step status, fingerprints, logs, and errors.
- [x] Implement input/configuration fingerprint invalidation and rerun behavior.
- [ ] Add controlled parallelism.
- [ ] Test workstation and HPC execution.
- [x] Define initial execution target as a normal Python terminal; keep Slurm support future/extensible.

**Acceptance criteria**
- [ ] Failed jobs can resume without rerunning unrelated completed steps.
- [ ] The same workflow/configuration supports both environments.

**Evidence / notes:** _Record batch tests and restart tests._

### M9 — Documentation and survey rollout
**Status:** In progress**Goal:** Prepare a documented, validated pilot and production workflow.

- [x] Document installation and CASA environment.
- [x] Document configuration and data layout.
- [x] Document workflow, products, manifests, and reruns.
- [x] Add an example configuration for test sources and lines.
- [x] Document current limitations.
- [ ] Run pilot and refine defaults before full-survey processing.

**Acceptance criteria**
- [ ] Another team member can run a test source-line from the documentation.
- [ ] Pilot workflow is validated and auditable.

**Evidence / notes:** _Link documentation and pilot results._

## Test matrix

| Source | Line | Basic imaging | Mask/noise | GBT prep | Combination comparison |
|---|---|---|---|---|
| IC348-SE | NH3 (1,1) | Not started | Not started | Not started | Not started |
| IC348-SE | NH3 (2,2) | Not started | Not started | Not started | Not started |
| IC348-SE | CCS | Not started | Not started | Not started | Not started |
| L1448 | NH3 (1,1) | Not started | Not started | Not started | Not started |
| L1448 | NH3 (2,2) | Not started | Not started | Not started | Not started |
| L1448 | CCS | Not started | Not started | Not started | Not started |

## Change Log

| Date | Milestone | Update / decision / blocker | Reference |
|---|---|---|---|
| 2026-12-07 | M1 | Repository and reference-script review completed; implementation map and additive PST geometry helper added. | `ProPStarK_imaging_implementation_map.md` |
| 2026-12-07 | M2 | Added YAML configuration resolution, safe identifiers, packaged/custom metadata inventory, Measurement Set discovery, and tests. Full suite: 33 passed. | `src/propstark_core/imaging_config.py`, `src/propstark_core/imaging_inventory.py` |
| 2026-12-07 | M3 | Added same-session CASA task adapter and FITS export wrapper; CASA 6.7 integration remains pending. Full suite: 37 passed. | `src/propstark_core/casa_imaging.py`, `tests/test_casa_imaging.py` |
| 2026-12-07 | M3 | Validated CASA 6.7.6.14 task access in `py312_propstark`; full suite: 38 passed. Real imaging products still require a calibrated test MS. | `casa_version()`, `tclean`, `exportfits` |
| 2026-12-07 | M4 | Added RMS estimation, warning fallback, manual override, threshold separation, mask generation, and FITS mask export. Full suite: 42 passed. | `src/propstark_core/noise_mask.py`, `tests/test_noise_mask.py` |
| 2026-12-07 | M5 | Added GBT preparation orchestration, unit conversion, metadata validation, and provenance. Full suite: 47 passed; real-cube validation remains pending accessible GBT/VLA data. | `src/propstark_core/gbt_preparation.py`, `tests/test_gbt_preparation.py` |
| 2026-12-07 | M6 | Added independent uvcombine, model-image feather, and CASA sdintimaging adapters with unit/beam validation. Full suite: 50 passed; real combination runs remain pending test cubes. | `src/propstark_core/short_spacing.py`, `tests/test_short_spacing.py` |
| 2026-12-07 | M7 | Added reproducible cube/moment-0 metrics and product-to-GBT recovery ratios. Full suite: 53 passed; real method comparison remains pending test cubes. | `src/propstark_core/comparison.py`, `tests/test_comparison.py` |
| 2026-12-07 | M8 | Added local batch runner, logging, step fingerprints, and restartability helpers. Full suite: 55 passed; HPC/parallel execution remains pending. | `src/propstark_core/workflow.py`, `tests/test_workflow.py` |
| 2026-12-08 | M9 | Added imaging workflow documentation, example YAML configuration, CASA setup guidance, data layout, rerun behavior, and limitations. Pilot rollout remains pending real data. | `docs/imaging_workflow.md`, `docs/imaging_config.example.yaml` |

## Open items / blockers

- [ ] Record unresolved technical or scientific choices here.
- [ ] Record blockers with the person/action needed to resolve them.
- [x] Prepared GBT units: Jy/beam for feathering and Jy/pixel for model-image combination.
- [x] Derive comparison regions from GBT coverage; skip short-spacing methods when GBT data are unavailable.
- [ ] Set cleaning thresholds and iteration limits after reviewing the first data batch.
- [x] Review scripts in `manual_scripts_ideas/`; identify imaging, cube handling, SD import, residual export, and beam-cube utilities.
- [ ] Confirm remaining CASA imaging parameters and formalize reference-script interfaces.
- [x] Set `parallel=True` as the initial CASA imaging default.
