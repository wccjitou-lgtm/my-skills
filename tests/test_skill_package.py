from __future__ import annotations

import builtins
import importlib.util
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = REPOSITORY_ROOT / "skills" / "catia-visual-replica"
REQUIRED_FILES = (
    "README.md",
    "SKILL.md",
    "agents/openai.yaml",
    "references/prompt-template.md",
    "references/quality-gates.md",
    "references/v8-success-patterns.md",
    "scripts/init_replica_project.py",
    "scripts/validate_manifest.py",
)
MOJIBAKE_MARKERS = (
    "\ufffd",
    "".join(chr(codepoint) for codepoint in (0x7459, 0x55DA)),
    chr(0x9225),
    "".join(chr(codepoint) for codepoint in (0x941F, 0x6B0F, 0x68DC)),
    "".join(chr(codepoint) for codepoint in (0x95B3, 0x3F)),
)
CREDENTIAL_PATTERNS = (
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bgithub[_]pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE[ ]KEY-----"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(
        r'''(?im)^\s*(?:password|passwd|secret|api[_-]?key)\s*[:=]\s*'''
        r'''["'][^"'{}\s][^"'\r\n]*["']'''
    ),
)
PERSONAL_PATH_PATTERNS = (
    re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s]+", re.IGNORECASE),
    re.compile(r"[A-Za-z]:[\\/]+Workspace_[^\\/\s]*", re.IGNORECASE),
    re.compile(r"(?<![A-Za-z0-9])/(?:Users|home)/[^/\s]+"),
)


def load_module(relative_path: str, module_name: str):
    path = SKILL_ROOT / relative_path
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise AssertionError(f"Unable to load module: {path}")
    module = importlib.util.module_from_spec(spec)
    previous_dont_write_bytecode = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = previous_dont_write_bytecode
    return module


def tracked_files() -> list[Path]:
    result = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=REPOSITORY_ROOT,
        capture_output=True,
        check=True,
        encoding="utf-8",
    )
    return [
        REPOSITORY_ROOT / relative_path
        for relative_path in result.stdout.split("\0")
        if relative_path
    ]


def valid_manifest() -> dict:
    source = r"C:\replica\input\front.png"
    return {
        "schema_version": 1,
        "project": {"name": "sample", "units": "mm"},
        "sources": [
            {
                "path": source,
                "sha256": "0" * 64,
                "width_px": 1000,
                "height_px": 800,
                "view": "front",
            }
        ],
        "calibration": {
            "known_dimensions": [
                {
                    "id": "overall-width",
                    "value_mm": 100.0,
                    "evidence": "annotated",
                    "source_path": source,
                }
            ],
            "px_per_mm_x": 10.0,
            "px_per_mm_y": 10.0,
        },
        "overall_dimensions_mm": {
            "width": 100.0,
            "height": 80.0,
            "thickness": 10.0,
        },
        "features": [
            {
                "id": "primary-outline",
                "operation": "pad",
                "evidence": "pixel-measured",
                "source_path": source,
                "z0_mm": 0.0,
                "height_mm": 2.0,
            }
        ],
        "unknown_regions": [],
        "outputs": {"catpart": None, "step": None, "stl": None, "views": []},
    }


class SkillPackageTests(unittest.TestCase):
    def test_required_package_files_exist(self):
        missing = [name for name in REQUIRED_FILES if not (SKILL_ROOT / name).is_file()]
        self.assertEqual(missing, [])

    def test_readmes_publish_install_and_download_contract(self):
        root_readme = (REPOSITORY_ROOT / "README.md").read_text(encoding="utf-8")
        skill_readme = (SKILL_ROOT / "README.md").read_text(encoding="utf-8")
        release_notes = (
            REPOSITORY_ROOT / "docs" / "releases" / "v1.0.0.md"
        ).read_text(encoding="utf-8")
        license_path = REPOSITORY_ROOT / "LICENSE"
        license_text = license_path.read_text(encoding="utf-8")
        clone_url = "https://github.com/wccjitou-lgtm/my-skills.git"
        source_zip_url = (
            "https://github.com/wccjitou-lgtm/my-skills/"
            "archive/refs/heads/main.zip"
        )
        stable_url = (
            "https://github.com/wccjitou-lgtm/my-skills/releases/latest/"
            "download/catia-visual-replica.zip"
        )
        self.assertIn(clone_url, root_readme)
        self.assertIn(source_zip_url, root_readme)
        self.assertIn(stable_url, root_readme)
        self.assertIn(stable_url, release_notes)
        self.assertTrue(license_path.is_file())
        self.assertIn("MIT License", license_text)
        self.assertIn("Copyright (c) 2026 wccjitou-lgtm", license_text)
        self.assertIn(
            "](skills/catia-visual-replica/README.md)",
            root_readme,
        )
        self.assertIn("](LICENSE)", root_readme)
        self.assertIn("将 `skills/catia-visual-replica` 复制到", root_readme)
        self.assertIn(
            r"%USERPROFILE%\.codex\skills\catia-visual-replica",
            root_readme,
        )
        self.assertIn(r"%USERPROFILE%\.codex\skills\catia-visual-replica", skill_readme)
        self.assertIn("Use $catia-visual-replica", skill_readme)
        self.assertIn("不等于制造级逆向工程", skill_readme)

    def test_tutorial_commands_use_installed_skill_directory_and_quoted_paths(self):
        skill_readme = (SKILL_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(
            "Set-Location -LiteralPath "
            "(Join-Path $env:USERPROFILE '.codex\\skills\\catia-visual-replica')",
            skill_readme,
        )
        self.assertIn(
            'python scripts/init_replica_project.py '
            '"C:\\path with spaces\\replica-project" --name replica-project',
            skill_readme,
        )
        self.assertIn(
            'python scripts/validate_manifest.py '
            '"C:\\path with spaces\\replica-project\\data\\geometry-manifest.json"',
            skill_readme,
        )
        self.assertIn(
            'python scripts/validate_manifest.py '
            '"C:\\path with spaces\\replica-project\\data\\geometry-manifest.json" '
            '--stage delivery',
            skill_readme,
        )

    def test_tracked_text_is_utf8_and_sanitized(self):
        drive = "C:"
        users_directory = "Users"
        home_directory = "home"
        example_user = "ExampleUser"
        workspace_prefix = "Workspace_"
        personal_path_examples = (
            f"{drive}\\{users_directory}\\{example_user}\\documents",
            f"{drive}/{users_directory}/{example_user}/documents",
            f"{drive}\\\\{users_directory}\\\\{example_user}\\\\documents",
            f"{drive.lower()}\\users\\{example_user.lower()}\\documents",
            f"{drive}\\{workspace_prefix}Project",
            f"{drive}/{workspace_prefix}Project/documents",
            f"{drive}\\\\{workspace_prefix}Project\\\\documents",
            f"/{users_directory}/{example_user}/documents",
            f"/{home_directory}/{example_user.lower()}/documents",
        )
        for example in personal_path_examples:
            self.assertTrue(any(pattern.search(example) for pattern in PERSONAL_PATH_PATTERNS))

        safe_example = f"{drive}\\path\\to\\front.png"
        self.assertFalse(
            any(pattern.search(safe_example) for pattern in PERSONAL_PATH_PATTERNS)
        )

        credential_examples = (
            "gh" + "p_" + "a" * 36,
            "github" + "_pat_" + "a" * 24,
            "-----BEGIN " + "PRIVATE KEY-----",
            "AKIA" + "A" * 16,
            "password" + ' = "not-a-real-password"',
        )
        for example in credential_examples:
            self.assertTrue(any(pattern.search(example) for pattern in CREDENTIAL_PATTERNS))

        for path in tracked_files():
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError as exc:
                self.fail(f"tracked file is not valid UTF-8: {path}: {exc}")
            for marker in MOJIBAKE_MARKERS:
                self.assertNotIn(marker, text, f"mojibake marker found in {path}")
            for pattern in CREDENTIAL_PATTERNS:
                self.assertIsNone(pattern.search(text), f"credential found in {path}")
            for pattern in PERSONAL_PATH_PATTERNS:
                self.assertIsNone(pattern.search(text), f"personal path found in {path}")

    def test_package_contains_no_runtime_cache(self):
        forbidden = [
            path
            for path in SKILL_ROOT.rglob("*")
            if path.name == "__pycache__" or path.suffix == ".pyc"
        ]
        self.assertEqual(forbidden, [])

    def test_initializer_preserves_existing_manifest(self):
        initializer = load_module(
            "scripts/init_replica_project.py", "published_init_replica_project"
        )
        with tempfile.TemporaryDirectory() as temporary_directory:
            project = Path(temporary_directory) / "sample"
            manifest_path, created = initializer.initialize_project(project, "sample")
            self.assertTrue(created)
            original = manifest_path.read_bytes()
            preserved_path, created_again = initializer.initialize_project(project, "other")
            self.assertFalse(created_again)
            self.assertEqual(preserved_path, manifest_path)
            self.assertEqual(manifest_path.read_bytes(), original)

    def test_initializer_preserves_manifest_created_during_collision(self):
        initializer = load_module(
            "scripts/init_replica_project.py", "published_init_collision"
        )
        sentinel = b'{"owner": "another-process"}\n'
        original_path_open = Path.open
        collision_triggered = False

        with tempfile.TemporaryDirectory() as temporary_directory:
            project = Path(temporary_directory) / "sample"
            manifest_path = project / "data" / "geometry-manifest.json"

            def collide_before_manifest_creation(path, mode="r", *args, **kwargs):
                nonlocal collision_triggered
                if path == manifest_path and mode in {"w", "x"} and not collision_triggered:
                    collision_triggered = True
                    with builtins.open(manifest_path, "wb") as manifest:
                        manifest.write(sentinel)
                return original_path_open(path, mode, *args, **kwargs)

            with patch.object(Path, "open", collide_before_manifest_creation):
                preserved_path, created = initializer.initialize_project(project, "sample")

            self.assertTrue(collision_triggered)
            self.assertFalse(created)
            self.assertEqual(preserved_path, manifest_path)
            self.assertEqual(manifest_path.read_bytes(), sentinel)

    def test_validator_accepts_minimal_valid_geometry_manifest(self):
        validator = load_module(
            "scripts/validate_manifest.py", "published_validate_manifest"
        )
        self.assertEqual(validator.validate_manifest(valid_manifest()), [])

    def test_validator_rejects_empty_object(self):
        validator = load_module(
            "scripts/validate_manifest.py", "published_validate_empty_object"
        )
        errors = validator.validate_manifest({})
        self.assertIn("schema_version must equal 1.", errors)

    def test_validator_cli_rejects_empty_object(self):
        validator_path = SKILL_ROOT / "scripts" / "validate_manifest.py"
        with tempfile.TemporaryDirectory() as temporary_directory:
            manifest_path = Path(temporary_directory) / "empty.json"
            manifest_path.write_text("{}\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(validator_path), str(manifest_path)],
                capture_output=True,
                text=True,
            )

        self.assertEqual(result.returncode, 1)
        self.assertTrue(
            any(line.startswith("ERROR:") for line in result.stdout.splitlines()),
            result.stdout,
        )

    def test_validator_rejects_empty_scaffold(self):
        initializer = load_module(
            "scripts/init_replica_project.py", "published_init_for_rejection"
        )
        validator = load_module(
            "scripts/validate_manifest.py", "published_validate_for_rejection"
        )
        errors = validator.validate_manifest(initializer.build_manifest("empty"))
        self.assertIn("sources must contain at least one reference image.", errors)
        self.assertIn("features must contain at least one modeled feature.", errors)


if __name__ == "__main__":
    unittest.main()
