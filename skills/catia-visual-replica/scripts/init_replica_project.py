#!/usr/bin/env python3
"""Create a non-destructive workspace for a CATIA visual-replica task."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


SUBDIRECTORIES = ("input", "data", "review", "catia", "output")


def build_manifest(project_name: str) -> dict:
    """Return a product-agnostic geometry manifest skeleton."""
    return {
        "schema_version": 1,
        "project": {
            "name": project_name,
            "units": "mm",
        },
        "sources": [],
        "calibration": {
            "known_dimensions": [],
            "px_per_mm_x": None,
            "px_per_mm_y": None,
        },
        "overall_dimensions_mm": {
            "width": None,
            "height": None,
            "thickness": None,
        },
        "features": [],
        "unknown_regions": [],
        "outputs": {
            "catpart": None,
            "step": None,
            "stl": None,
            "views": [],
        },
    }


def initialize_project(project_dir: Path, project_name: str | None = None) -> tuple[Path, bool]:
    """Create directories and a manifest, preserving all existing files."""
    if project_dir.exists() and not project_dir.is_dir():
        raise ValueError(f"Project path is not a directory: {project_dir}")

    project_dir.mkdir(parents=True, exist_ok=True)
    for name in SUBDIRECTORIES:
        (project_dir / name).mkdir(exist_ok=True)

    name = (project_name or project_dir.name).strip()
    if not name:
        raise ValueError("Project name cannot be empty.")

    manifest_path = project_dir / "data" / "geometry-manifest.json"
    if manifest_path.exists():
        if not manifest_path.is_file():
            raise ValueError(f"Manifest path is not a file: {manifest_path}")
        return manifest_path, False

    content = json.dumps(build_manifest(name), ensure_ascii=False, indent=2) + "\n"
    try:
        with manifest_path.open("x", encoding="utf-8") as manifest:
            manifest.write(content)
    except FileExistsError:
        if not manifest_path.is_file():
            raise ValueError(f"Manifest path is not a file: {manifest_path}")
        return manifest_path, False
    return manifest_path, True


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Initialize a non-destructive CATIA visual-replica project."
    )
    parser.add_argument("project_dir", type=Path, help="Project directory to create or reuse.")
    parser.add_argument("--name", help="Project name stored in the initial manifest.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        project_dir = args.project_dir.expanduser().resolve()
        manifest_path, created = initialize_project(project_dir, args.name)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    state = "created" if created else "preserved"
    print(f"project={project_dir}")
    print(f"manifest={state}:{manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
