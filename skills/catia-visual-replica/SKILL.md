---
name: catia-visual-replica
description: Use when reproducing a photographed or dimensioned product in CATIA V5 with visual 1:1 fidelity, including calibrated image measurement, asymmetric detail tracing, layered solids, safe isolated CATIA automation, and CATPart/STEP/STL/view validation.
---

# CATIA Visual Replica

## Purpose

Reproduce the complete visible form of a photographed or dimensioned product in CATIA V5 without replacing distinctive geometry with generic primitives. Treat “visual 1:1” as agreement with annotated dimensions and calibrated visible geometry, not as proof of invisible construction, tolerances, or manufacturing accuracy.

## Required references

Read these files from this Skill directory:

- Read `references/prompt-template.md` when preparing the execution prompt or reproducing the ESC 60A v8 result.
- Read `references/v8-success-patterns.md` before tracing or constructing detailed geometry.
- Read `references/quality-gates.md` before CATIA generation and again before delivery.

Use `scripts/init_replica_project.py` to create a non-destructive task scaffold. Use `scripts/validate_manifest.py` before CATIA generation and before final delivery.

## Non-negotiable rules

- Preserve every visible silhouette break, recess, hole, slot, rib, marking, terminal, pad, and layer that materially affects the reference appearance.
- Do not substitute a regular polygon, rectangle, cylinder, mirrored pattern, or flat decal for a distinctive visible contour unless the reference supports that construction.
- Track left and right details independently. Symmetry is evidence only when the image or dimensions demonstrate it.
- Record every dimension as `annotated`, `pixel-measured`, `proportional-inference`, or `unknown`. Never promote an inference to an annotated fact.
- Use at least one annotated or measured dimension to establish millimetre scale. When X and Y calibrations differ, diagnose perspective or image distortion instead of silently averaging them.
- Infer Z layering from side, oblique, or section evidence. If only a front image exists, label unverified heights and hidden structure as assumptions.
- Create new, incrementally versioned outputs. Never overwrite the user’s original CATPart or bind automation to an unidentified CATIA document.
- Do not claim manufacturing-grade accuracy, internal construction, fit, material properties, or tolerances from a single reference image.

## Workflow

### 1. Register evidence

Record every input image’s absolute path, pixel dimensions, SHA-256 hash, view direction, and whether perspective correction was applied. Identify all explicit dimensions and their endpoints.

If there is no usable scale dimension, stop before claiming millimetre-level 1:1 accuracy. A proportional visual model may continue only with that limitation stated.

### 2. Initialize the project

Run:

    python scripts/init_replica_project.py ABSOLUTE_PROJECT_DIRECTORY --name PROJECT_NAME

The command creates `input`, `data`, `review`, `catia`, and `output` directories plus `data/geometry-manifest.json`. It preserves every existing file.

Copying input files is optional. If source images remain elsewhere, store their original absolute paths and hashes in the manifest.

### 3. Calibrate the image

For each known dimension:

1. Identify the exact pixel endpoints on the undistorted working image.
2. Calculate pixels per millimetre independently for X and Y.
3. Compare all available scale constraints.
4. Explain conflicts caused by perspective, crop, lens distortion, ambiguous arrow endpoints, or drawing resampling.
5. Select the calibration supported by the strongest evidence and retain the residual error.

Do not use screen-rendered preview size as image pixel size.

### 4. Build the geometry manifest

Decompose the object into:

- full continuous primary silhouette;
- mounting holes and through-cuts;
- recesses, slots, grooves, ribs, and reliefs;
- cover plates and layered surface features;
- terminals, pads, fasteners, and visible accessories;
- logos, letters, counters, and internal marking holes;
- side-wall steps and all visible Z layers.

For each feature record a unique ID, operation, evidence class, source image, profile data or measurement notes, `z0_mm`, `height_mm`, colour/material appearance, and uncertainty. Record invisible or ambiguous regions under `unknown_regions` with an explicit description.

Run:

    python scripts/validate_manifest.py ABSOLUTE_PATH_TO_geometry-manifest.json

Fix every reported error before generating CATIA geometry.

### 5. Trace distinctive visible contours

- Trace the whole central body and side wings as one continuous primary outline when the reference shows continuity.
- Use real closed loops for nested polygons, letter counters, logo holes, and openings.
- Retain small contour changes that remain visible at delivery scale.
- Use separate profiles for visually separate layers; do not fake stacked geometry with colour alone.
- Keep raw pixel traces, simplified manufacturing profiles, and final CAD profiles distinguishable in the evidence record.

Pixel antialiasing is not geometry. Simplify only below the documented visual tolerance and compare the result after simplification.

### 6. Construct Z layers

Use side or oblique evidence to order the PCB/base, cover, overlays, terminals, markings, and raised details. Build terminals as separate outer, inner, and height layers when those layers are visible.

Every CATIA body or geometrical set must have a descriptive name that maps back to a manifest feature ID. Apply colours only after topology and layer order are correct.

### 7. Operate CATIA safely

1. Inspect running CATIA windows and documents.
2. Launch or select a dedicated session for this task and record its process/window identity.
3. Create a new CATPart in that session.
4. Before every save, export, close, or destructive action, verify the active document name and intended versioned output path.
5. Do not close, save over, or modify any pre-existing user document.

If the environment cannot reliably identify a dedicated target window or document, stop automation and report the safety blocker. Generating a CATScript or VBS file is acceptable; executing it against an unknown session is not.

### 8. Export versioned deliverables

Produce:

- editable CATPart;
- STEP solid exchange file;
- STL visual/mesh exchange file;
- front orthographic view;
- side view;
- one oblique/isometric view;
- geometry manifest and validation log.

Use an incrementing suffix such as `_v1`, `_v2`, or `_v8` in every deliverable name. Never overwrite an earlier version.

### 9. Verify and iterate

Apply every gate in `references/quality-gates.md`. At minimum:

- confirm annotated dimension constraints;
- compare calibrated outline overlays or landmark residuals;
- inspect front and side layer order;
- verify CATPart reopen;
- verify STEP contains non-empty solid geometry;
- verify STL is parseable and its bounding box matches expected overall dimensions;
- confirm required microdetails and independent left/right features are present.

After recording every final output path, run:

    python scripts/validate_manifest.py ABSOLUTE_PATH_TO_geometry-manifest.json --stage delivery

Raw pixel equality is not a valid sole metric because camera projection, lighting, antialiasing, and rendering differ. Report dimension residuals separately from image-comparison diagnostics.

## Completion report

Report:

- input evidence and calibration basis;
- output files and version;
- implemented visible feature inventory;
- actual validation commands and results;
- assumptions and unknown regions;
- failures or checks not run;
- the distinction between visual replication and manufacturing accuracy.

Do not call the task complete when a required detail is missing, an export is empty, CATIA reopen fails, or validation results are unrecorded.
