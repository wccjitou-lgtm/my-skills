#!/usr/bin/env python3
"""Validate a CATIA visual-replica geometry manifest."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path, PureWindowsPath
from typing import Any


EVIDENCE_CLASSES = {
    "annotated",
    "pixel-measured",
    "proportional-inference",
    "unknown",
}
OPERATIONS = {
    "pad",
    "pocket",
    "profile",
    "overlay",
    "terminal",
    "marking",
}
SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")
VERSION_RE = re.compile(r"(?:^|[_-])v\d+(?:$|[_-])", re.IGNORECASE)


def is_number(value: Any) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(float(value))
    )


def is_positive(value: Any) -> bool:
    return is_number(value) and float(value) > 0


def is_absolute_path(value: Any) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    return Path(value).is_absolute() or PureWindowsPath(value).is_absolute()


def path_key(value: str) -> str:
    return str(PureWindowsPath(value)).replace("/", "\\").casefold()


def path_suffix(value: str) -> str:
    return PureWindowsPath(value).suffix.casefold()


def is_versioned_path(value: str) -> bool:
    stem = PureWindowsPath(value).stem
    return bool(VERSION_RE.search(stem))


def expect_mapping(value: Any, field: str, errors: list[str]) -> dict[str, Any]:
    if not isinstance(value, dict):
        errors.append(f"{field} must be an object.")
        return {}
    return value


def expect_list(value: Any, field: str, errors: list[str]) -> list[Any]:
    if not isinstance(value, list):
        errors.append(f"{field} must be an array.")
        return []
    return value


def validate_sources(data: dict[str, Any], errors: list[str]) -> None:
    sources = expect_list(data.get("sources"), "sources", errors)
    if not sources:
        errors.append("sources must contain at least one reference image.")
        return

    seen_paths: set[str] = set()
    for index, raw_source in enumerate(sources):
        field = f"sources[{index}]"
        source = expect_mapping(raw_source, field, errors)
        source_path = source.get("path")
        if not is_absolute_path(source_path):
            errors.append(f"{field}.path must be a non-empty absolute path.")
        elif path_key(source_path) in seen_paths:
            errors.append(f"{field}.path duplicates another source path.")
        else:
            seen_paths.add(path_key(source_path))

        sha256 = source.get("sha256")
        if not isinstance(sha256, str) or not SHA256_RE.fullmatch(sha256):
            errors.append(f"{field}.sha256 must contain exactly 64 hexadecimal characters.")

        if not is_positive(source.get("width_px")):
            errors.append(f"{field}.width_px must be positive.")
        if not is_positive(source.get("height_px")):
            errors.append(f"{field}.height_px must be positive.")
        if not isinstance(source.get("view"), str) or not source["view"].strip():
            errors.append(f"{field}.view must be a non-empty description.")


def validate_calibration(data: dict[str, Any], errors: list[str]) -> None:
    calibration = expect_mapping(data.get("calibration"), "calibration", errors)
    dimensions = expect_list(
        calibration.get("known_dimensions"),
        "calibration.known_dimensions",
        errors,
    )
    if not dimensions:
        errors.append("calibration.known_dimensions must contain at least one dimension.")

    valid_dimension_found = False
    for index, raw_dimension in enumerate(dimensions):
        field = f"calibration.known_dimensions[{index}]"
        dimension = expect_mapping(raw_dimension, field, errors)
        value = dimension.get("value_mm")
        if not is_positive(value):
            errors.append(f"{field}.value_mm must be positive.")
        else:
            valid_dimension_found = True

        evidence = dimension.get("evidence")
        if evidence not in EVIDENCE_CLASSES - {"unknown"}:
            errors.append(
                f"{field}.evidence must be annotated, pixel-measured, or proportional-inference."
            )
        source_path = dimension.get("source_path")
        if not is_absolute_path(source_path):
            errors.append(f"{field}.source_path must be an absolute path.")

    if dimensions and not valid_dimension_found:
        errors.append("calibration must include at least one positive known dimension.")

    for axis in ("px_per_mm_x", "px_per_mm_y"):
        if not is_positive(calibration.get(axis)):
            errors.append(f"calibration.{axis} must be positive.")


def validate_overall_dimensions(data: dict[str, Any], errors: list[str]) -> None:
    dimensions = expect_mapping(
        data.get("overall_dimensions_mm"),
        "overall_dimensions_mm",
        errors,
    )
    for name in ("width", "height", "thickness"):
        if not is_positive(dimensions.get(name)):
            errors.append(f"overall_dimensions_mm.{name} must be positive.")


def validate_features(data: dict[str, Any], errors: list[str]) -> None:
    features = expect_list(data.get("features"), "features", errors)
    if not features:
        errors.append("features must contain at least one modeled feature.")
        return

    seen_ids: set[str] = set()
    for index, raw_feature in enumerate(features):
        field = f"features[{index}]"
        feature = expect_mapping(raw_feature, field, errors)

        feature_id = feature.get("id")
        if not isinstance(feature_id, str) or not feature_id.strip():
            errors.append(f"{field}.id must be a non-empty string.")
        elif feature_id in seen_ids:
            errors.append(f"{field}.id duplicates feature ID {feature_id!r}.")
        else:
            seen_ids.add(feature_id)

        if feature.get("operation") not in OPERATIONS:
            allowed = ", ".join(sorted(OPERATIONS))
            errors.append(f"{field}.operation must be one of: {allowed}.")
        if feature.get("evidence") not in EVIDENCE_CLASSES:
            allowed = ", ".join(sorted(EVIDENCE_CLASSES))
            errors.append(f"{field}.evidence must be one of: {allowed}.")

        z0 = feature.get("z0_mm")
        height = feature.get("height_mm")
        if not is_number(z0):
            errors.append(f"{field}.z0_mm must be a finite number.")
        elif float(z0) < 0:
            errors.append(f"{field}.z0_mm must be non-negative.")
        if not is_positive(height):
            errors.append(f"{field}.height_mm must be positive.")
        if is_number(z0) and is_number(height) and float(z0) + float(height) < 0:
            errors.append(f"{field} has a negative maximum Z extent.")

        source_path = feature.get("source_path")
        if feature.get("evidence") != "unknown" and not is_absolute_path(source_path):
            errors.append(
                f"{field}.source_path must be absolute for non-unknown evidence."
            )


def validate_unknown_regions(data: dict[str, Any], errors: list[str]) -> None:
    regions = expect_list(data.get("unknown_regions"), "unknown_regions", errors)
    for index, raw_region in enumerate(regions):
        field = f"unknown_regions[{index}]"
        region = expect_mapping(raw_region, field, errors)
        description = region.get("description")
        if not isinstance(description, str) or not description.strip():
            errors.append(f"{field}.description must be non-empty.")


def validate_outputs(
    data: dict[str, Any],
    errors: list[str],
    *,
    require_delivery: bool,
) -> None:
    outputs = expect_mapping(data.get("outputs"), "outputs", errors)
    expected = {
        "catpart": {".catpart"},
        "step": {".step", ".stp"},
        "stl": {".stl"},
    }
    populated_paths: list[tuple[str, str]] = []

    for field, suffixes in expected.items():
        value = outputs.get(field)
        if value is None and not require_delivery:
            continue
        if not is_absolute_path(value):
            errors.append(f"outputs.{field} must be a non-empty absolute path.")
            continue
        if path_suffix(value) not in suffixes:
            allowed = ", ".join(sorted(suffixes))
            errors.append(f"outputs.{field} must use one of these extensions: {allowed}.")
        if not is_versioned_path(value):
            errors.append(f"outputs.{field} filename must contain a version such as _v1.")
        populated_paths.append((f"outputs.{field}", value))

    views = expect_list(outputs.get("views"), "outputs.views", errors)
    if require_delivery and len(views) < 3:
        errors.append("outputs.views must contain front, side, and oblique view paths.")
    for index, value in enumerate(views):
        field = f"outputs.views[{index}]"
        if not is_absolute_path(value):
            errors.append(f"{field} must be a non-empty absolute path.")
            continue
        if path_suffix(value) not in {".png", ".jpg", ".jpeg", ".bmp"}:
            errors.append(f"{field} must be an image path.")
        if not is_versioned_path(value):
            errors.append(f"{field} filename must contain a version such as _v1.")
        populated_paths.append((field, value))

    seen_paths: dict[str, str] = {}
    for field, value in populated_paths:
        key = path_key(value)
        if key in seen_paths:
            errors.append(f"{field} duplicates {seen_paths[key]}.")
        else:
            seen_paths[key] = field


def validate_manifest(data: Any, *, require_delivery: bool = False) -> list[str]:
    errors: list[str] = []
    root = expect_mapping(data, "manifest", errors)
    if not isinstance(data, dict):
        return errors

    if root.get("schema_version") != 1:
        errors.append("schema_version must equal 1.")

    project = expect_mapping(root.get("project"), "project", errors)
    if not isinstance(project.get("name"), str) or not project["name"].strip():
        errors.append("project.name must be a non-empty string.")
    if project.get("units") != "mm":
        errors.append("project.units must equal 'mm'.")

    validate_sources(root, errors)
    validate_calibration(root, errors)
    validate_overall_dimensions(root, errors)
    validate_features(root, errors)
    validate_unknown_regions(root, errors)
    validate_outputs(root, errors, require_delivery=require_delivery)
    return errors


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate a CATIA visual-replica geometry manifest."
    )
    parser.add_argument("manifest", type=Path, help="Path to geometry-manifest.json.")
    parser.add_argument(
        "--stage",
        choices=("geometry", "delivery"),
        default="geometry",
        help="Require export paths and three views at the delivery stage.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    manifest_path = args.manifest.expanduser()
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"ERROR: manifest not found: {manifest_path}")
        return 1
    except (OSError, UnicodeError) as exc:
        print(f"ERROR: unable to read manifest: {exc}")
        return 1
    except json.JSONDecodeError as exc:
        print(f"ERROR: invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}")
        return 1

    errors = validate_manifest(data, require_delivery=args.stage == "delivery")
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print(f"VALID: {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
