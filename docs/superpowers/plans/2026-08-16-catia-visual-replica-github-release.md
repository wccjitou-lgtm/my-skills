# CATIA Visual Replica GitHub Release Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create the public `wccjitou-lgtm/my-skills` repository, publish a cleaned and documented `catia-visual-replica` skill, and attach a verified installable ZIP to release `v1.0.0`.

**Architecture:** Keep the repository collection-oriented: repository-level discovery and licensing live at the root, while the complete installable unit lives under `skills/catia-visual-replica/`. Keep the two Python tools' public function names, CLI arguments, manifest schema, and valid-manifest behavior compatible while intentionally hardening empty-object validation and atomic manifest creation for `v1.0.0`; rewrite corrupted public-facing text as valid UTF-8, validate the package locally, then create the empty GitHub repository, push `main`, tag it, and publish one release asset.

**Tech Stack:** Git, GitHub CLI, Python 3.11 standard library, `unittest`, Markdown, YAML, PowerShell, GitHub Releases.

---

## File map

- Create `.gitignore`: exclude Python caches, local environments, temporary work, and `dist/` release artifacts.
- Create `LICENSE`: MIT license for the public collection.
- Create `README.md`: repository introduction, skill index, installation choices, and stable download links.
- Create `docs/releases/v1.0.0.md`: release notes used by GitHub Release.
- Retain `docs/superpowers/specs/2026-08-16-catia-visual-replica-github-release-design.md`: approved design record.
- Create `docs/superpowers/plans/2026-08-16-catia-visual-replica-github-release.md`: this execution plan.
- Create `skills/catia-visual-replica/README.md`: complete Chinese tutorial with a short English summary.
- Create `skills/catia-visual-replica/SKILL.md`: cleaned UTF-8 skill instructions with unchanged workflow and safety rules.
- Create `skills/catia-visual-replica/agents/openai.yaml`: cleaned display metadata.
- Create `skills/catia-visual-replica/references/prompt-template.md`: portable prompt template without personal paths.
- Create `skills/catia-visual-replica/references/quality-gates.md`: clean UTF-8 blocking and diagnostic gates.
- Create `skills/catia-visual-replica/references/v8-success-patterns.md`: clean UTF-8 transferable modeling patterns.
- Create `skills/catia-visual-replica/scripts/init_replica_project.py`: compatible initializer with atomic exclusive manifest creation.
- Create `skills/catia-visual-replica/scripts/validate_manifest.py`: compatible validator that intentionally rejects an empty JSON object.
- Create `tests/test_skill_package.py`: package contract, encoding, path hygiene, initializer, validator, and documentation tests.
- Generate but do not commit `dist/catia-visual-replica.zip`: release asset whose root is `catia-visual-replica/`.

### Task 1: Establish the package contract with RED tests

**Files:**
- Create: `tests/test_skill_package.py`

- [ ] **Step 1: Add the complete package contract test**

Create `tests/test_skill_package.py` with this content:

```python
from __future__ import annotations

import importlib.util
import re
import tempfile
import unittest
from pathlib import Path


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
TEXT_SUFFIXES = {".md", ".yaml", ".py"}
FORBIDDEN_TEXT = (
    "\ufffd",
    "".join(chr(codepoint) for codepoint in (0x7459, 0x55DA)),
    chr(0x9225),
    "gho_",
    "github_pat_",
)
PERSONAL_PATH_PATTERNS = (
    re.compile(r"[A-Za-z]:\\Users\\[^\\\s]+"),
    re.compile(r"[A-Za-z]:\\Workspace_[^\\\s]+\\"),
)


def load_module(relative_path: str, module_name: str):
    path = SKILL_ROOT / relative_path
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise AssertionError(f"Unable to load module: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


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

    def test_public_text_is_utf8_and_sanitized(self):
        for path in SKILL_ROOT.rglob("*"):
            if not path.is_file() or path.suffix not in TEXT_SUFFIXES:
                continue
            text = path.read_text(encoding="utf-8")
            for forbidden in FORBIDDEN_TEXT:
                self.assertNotIn(forbidden, text, f"{forbidden!r} found in {path}")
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

    def test_validator_accepts_minimal_valid_geometry_manifest(self):
        validator = load_module(
            "scripts/validate_manifest.py", "published_validate_manifest"
        )
        self.assertEqual(validator.validate_manifest(valid_manifest()), [])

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
```

- [ ] **Step 2: Run the package contract test and verify RED**

Run:

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
python -m unittest tests.test_skill_package -v
```

Expected: failures or errors identifying the missing `skills/catia-visual-replica` files. A test-discovery failure does not count; the test module itself must run.

### Task 2: Publish the cleaned core skill

**Files:**
- Create: `skills/catia-visual-replica/SKILL.md`
- Create: `skills/catia-visual-replica/agents/openai.yaml`
- Create: `skills/catia-visual-replica/references/prompt-template.md`
- Create: `skills/catia-visual-replica/references/quality-gates.md`
- Create: `skills/catia-visual-replica/references/v8-success-patterns.md`
- Create: `skills/catia-visual-replica/scripts/init_replica_project.py`
- Create: `skills/catia-visual-replica/scripts/validate_manifest.py`

- [ ] **Step 1: Add and harden the two compatible Python tools**

Read these installed sources as the compatibility baseline and add the public tools through `apply_patch`:

```text
%USERPROFILE%\.codex\skills\catia-visual-replica\scripts\init_replica_project.py
%USERPROFILE%\.codex\skills\catia-visual-replica\scripts\validate_manifest.py
```

Do not copy `__pycache__`. Preserve public function names, command-line arguments, manifest schema, evidence classes, operation classes, and valid-manifest behavior. `v1.0.0` intentionally differs for two invalid edge cases only: `validate_manifest({})` must return validation errors and its CLI must exit 1 with `ERROR:` output; the initializer must create the manifest with exclusive mode and preserve a regular file that appears during a creation race. This release does not claim byte or content equivalence with the installed scripts for every invalid case.

Before changing either production script, add and run these regression tests:

- function-level empty-object validation includes `schema_version must equal 1.`;
- CLI validation of a temporary `{}` file exits 1 and emits at least one `ERROR:` line;
- a deterministic `Path.open` collision creates a sentinel manifest immediately before creation, then verifies the sentinel is preserved byte-for-byte and `created` is false.

The three focused tests must first fail for the existing behaviors, not because of syntax or import errors. After the minimal fixes, rerun them and require all three to pass.

- [ ] **Step 2: Add the cleaned `SKILL.md` and agent metadata**

Use the installed `SKILL.md` as the behavioral source. Preserve its frontmatter, nine-stage workflow, completion report, safety rules, delivery contract, and required-reference routing. Replace corrupted punctuation with normal UTF-8 punctuation.

Create `agents/openai.yaml` with exactly:

```yaml
interface:
  display_name: "CATIA Visual Replica"
  short_description: "根据标注尺寸与参考图完成 CATIA V5 视觉 1:1 复刻"
  default_prompt: "Use $catia-visual-replica to reproduce the supplied reference image as a detailed, calibrated CATIA V5 visual model."
policy:
  allow_implicit_invocation: true
```

- [ ] **Step 3: Rewrite the three references as clean UTF-8**

`prompt-template.md` must contain these sections and no personal path:

```markdown
# CATIA 视觉 1:1 复刻提示词
## 使用方法
## 通用提示词
### A. 输入登记与证据分级
### B. 尺寸标定
### C. 几何拆解
### D. 审计清单
### E. CATIA 安全与建模
### F. 输出要求
### G. 验证门槛
## ESC 60A v8 效果复现示例
```

In the ESC example, use portable values such as `C:\path\to\reference.png`, retain the documented `44.0 × 45.6 × 8.0 mm` envelope, `4.0 mm` mounting holes, `30.5 mm` spacing, and label the example evidence as reproduction constraints rather than manufacturer truth.

`quality-gates.md` must contain the minimal manifest schema plus Gates 1 through 8 for evidence, calibration, contour, solids/layers, CATIA session safety, deliverables, dimensions/mesh, and visual comparison. It must clearly distinguish blocking gates from diagnostics and end with the single-image accuracy limitation.

`v8-success-patterns.md` must contain the ten transferable patterns: calibration, continuous primary outline, independent left/right tracing, real inner loops, typographic counters, layered terminals, separate front/side evidence, visual thresholds, isolated CATIA sessions, and the export/reopen loop. Do not preserve any corrupted characters.

- [ ] **Step 4: Run the tests and verify only the missing README remains**

Run:

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
python -m unittest tests.test_skill_package -v
```

Expected: `test_required_package_files_exist` fails only for `README.md`; the empty-object function and CLI regressions, atomic collision regression, existing initializer and validator checks, UTF-8, path hygiene, and cache tests all pass.

### Task 3: Add repository documentation, license, and release notes

**Files:**
- Modify: `tests/test_skill_package.py`
- Create: `.gitignore`
- Create: `LICENSE`
- Create: `README.md`
- Create: `skills/catia-visual-replica/README.md`
- Create: `docs/releases/v1.0.0.md`

- [ ] **Step 1: Extend tests for documentation and stable links**

Add this test method to `SkillPackageTests`:

```python
    def test_readmes_publish_install_and_download_contract(self):
        root_readme = (REPOSITORY_ROOT / "README.md").read_text(encoding="utf-8")
        skill_readme = (SKILL_ROOT / "README.md").read_text(encoding="utf-8")
        stable_url = (
            "https://github.com/wccjitou-lgtm/my-skills/releases/latest/"
            "download/catia-visual-replica.zip"
        )
        self.assertIn(stable_url, root_readme)
        self.assertIn(r"%USERPROFILE%\.codex\skills\catia-visual-replica", skill_readme)
        self.assertIn("Use $catia-visual-replica", skill_readme)
        self.assertIn("不等于制造级逆向工程", skill_readme)
```

- [ ] **Step 2: Run the new test and verify RED**

Run:

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
python -m unittest tests.test_skill_package.SkillPackageTests.test_readmes_publish_install_and_download_contract -v
```

Expected: error for missing root or skill README.

- [ ] **Step 3: Add repository hygiene and MIT license**

Create `.gitignore` with:

```gitignore
__pycache__/
*.py[cod]
.pytest_cache/
.venv/
venv/
dist/
work/
*.tmp
```

Create the standard MIT License using copyright line:

```text
Copyright (c) 2026 wccjitou-lgtm
```

- [ ] **Step 4: Write the root README**

Use the title `# My Skills`, describe the repository as a curated Codex skill collection, list `catia-visual-replica`, include a short English summary, and include all three acquisition methods:

```text
git clone https://github.com/wccjitou-lgtm/my-skills.git
https://github.com/wccjitou-lgtm/my-skills/releases/latest/download/catia-visual-replica.zip
https://github.com/wccjitou-lgtm/my-skills/archive/refs/heads/main.zip
```

State that the release ZIP is the recommended download for one skill and link to `skills/catia-visual-replica/README.md` for the tutorial.

- [ ] **Step 5: Write the complete skill tutorial**

Create `skills/catia-visual-replica/README.md` with these exact sections:

```markdown
# CATIA Visual Replica
## 简介
## 适用场景
## 不适用场景
## 环境要求
## 下载与安装
## 最小调用示例
## 完整工作流
## 两个辅助工具
## CATIA 安全规则
## 精度边界
## 目录结构
## 常见问题
## English summary
```

Document Python 3.11+, Pillow, and CATIA V5 as prerequisites; Windows installation to `%USERPROFILE%\.codex\skills\catia-visual-replica`; the prompt prefix `Use $catia-visual-replica`; both Python commands; versioned outputs; isolated CATIA sessions; and the explicit statement “视觉复刻不等于制造级逆向工程”.

- [ ] **Step 6: Add v1.0.0 release notes**

Create `docs/releases/v1.0.0.md` describing the initial public release, included files, non-destructive initializer, manifest validator, tutorial, safety guarantees, and the visual-versus-manufacturing accuracy limitation. Include the stable asset link.

- [ ] **Step 7: Run all tests and verify GREEN**

Run:

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
python -m unittest discover -s tests -v
```

Expected: all tests pass with `OK` and no cache files appear under the skill package.

- [ ] **Step 8: Commit the tested package and documentation**

Run:

```powershell
git status -sb
git add -- .gitignore LICENSE README.md docs/releases/v1.0.0.md tests/test_skill_package.py skills/catia-visual-replica
git commit -m "Publish CATIA visual replica skill"
```

Expected: one commit containing only the public package, documentation, release notes, tests, license, and ignore rules.

### Task 4: Run the complete local publication gate

**Files:**
- Verify only; no tracked file changes expected.

- [ ] **Step 1: Run Python, text, and Git checks**

Run:

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
python -m unittest discover -s tests -v
python -c "from pathlib import Path; files=[p for p in Path('skills/catia-visual-replica').rglob('*') if p.is_file() and p.suffix in {'.md','.yaml','.py'}]; [p.read_text(encoding='utf-8') for p in files]; print(f'UTF8_OK={len(files)}')"
python -c "from pathlib import Path; files=[Path('skills/catia-visual-replica/scripts/init_replica_project.py'),Path('skills/catia-visual-replica/scripts/validate_manifest.py')]; [compile(p.read_text(encoding='utf-8'), str(p), 'exec') for p in files]; print('PYTHON_COMPILE_OK=2')"
git diff --check
git status -sb
```

Expected: tests `OK`, `UTF8_OK=8`, `PYTHON_COMPILE_OK=2`, no diff-check output, and a clean `main` branch.

- [ ] **Step 2: Scan the complete tracked tree and Git history**

Run the tracked-tree regression, which enumerates `git ls-files` and reads every tracked file as UTF-8:

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
python -m unittest tests.test_skill_package.SkillPackageTests.test_tracked_text_is_utf8_and_sanitized -v
```

The scanner must cover all tracked text, not a selected directory list. Credential patterns must require a high-confidence complete shape: a full-length GitHub token, a private-key header, an access-key identifier, or a quoted password/secret/API-key assignment. Personal absolute paths and known mojibake markers are also blocking. Build detector fixtures from string fragments or Unicode code points so a bare token prefix or corruption example in the test does not trigger itself. Portable `%USERPROFILE%` and `C:\path\to` examples remain allowed.

Then inspect all reachable history and author metadata with the same high-confidence patterns:

```powershell
$historyPatches = @(git log --all --format='commit %H' -p --no-ext-diff)
$authorMetadata = @(git log --all --format='%H%x09%an%x09%ae')
```

Feed these in-memory values to the same high-confidence detectors; do not print the raw history or matched secret material. A history scanner should report only the commit ID, finding category, and affected path. Current-tree findings must be fixed before publication. Historical personal paths or author-email findings require an explicit user decision to accept the history or authorize rewriting it; never rewrite history automatically.

- [ ] **Step 3: Record the installed-source inventory and key-file baseline**

Run:

```powershell
Get-ChildItem (Join-Path $env:USERPROFILE '.codex\skills\catia-visual-replica') -Recurse -File |
  Get-FileHash -Algorithm SHA256 |
  Sort-Object Path |
  Select-Object Path,Hash
```

Record the inventory for comparison only and do not write to this installed directory. Matching the current inventory and previously recorded hashes for key files is evidence that the current snapshot and key-file baseline are consistent; it is not complete proof of task-wide before/after immutability unless a full pre-task inventory was captured.

### Task 5: Build and inspect the release ZIP

**Files:**
- Generate: `dist/catia-visual-replica.zip` (ignored by Git)

- [ ] **Step 1: Build the ZIP with the correct root**

Run from the repository root:

```powershell
New-Item -ItemType Directory -Path 'dist' -Force | Out-Null
Push-Location 'skills'
try {
    tar.exe -a -c -f '..\dist\catia-visual-replica.zip' 'catia-visual-replica'
} finally {
    Pop-Location
}
```

Expected: `dist/catia-visual-replica.zip` exists and is non-empty.

- [ ] **Step 2: Inspect the ZIP contract**

Run:

```powershell
python -c "from pathlib import Path; from zipfile import ZipFile; p=Path('dist/catia-visual-replica.zip'); z=ZipFile(p); names=z.namelist(); assert names and all(n.startswith('catia-visual-replica/') for n in names); assert not any('__pycache__' in n or n.endswith('.pyc') or '/.git/' in n for n in names); required={'catia-visual-replica/SKILL.md','catia-visual-replica/README.md','catia-visual-replica/scripts/init_replica_project.py','catia-visual-replica/scripts/validate_manifest.py'}; assert required.issubset(names); print(f'ZIP_OK={len(names)}'); print(f'ZIP_SIZE={p.stat().st_size}')"
Get-FileHash 'dist\catia-visual-replica.zip' -Algorithm SHA256
git status -sb
```

Expected: `ZIP_OK` and `ZIP_SIZE` are positive, a SHA-256 is printed, and Git remains clean because `dist/` is ignored.

### Task 6: Create the public GitHub repository and push main

**Files:**
- External state: create `https://github.com/wccjitou-lgtm/my-skills` and configure local `origin`.

- [ ] **Step 1: Reconfirm prerequisites and remote absence**

Run:

```powershell
gh auth status
gh repo view wccjitou-lgtm/my-skills --json nameWithOwner,url,visibility
git status -sb
git remote -v
```

Expected: authentication succeeds; repository lookup reports that the repository does not exist; Git is clean; no `origin` is configured. If the repository exists, stop instead of choosing another name.

- [ ] **Step 2: Create and push the approved public repository**

Run:

```powershell
gh repo create wccjitou-lgtm/my-skills --public --description "Curated Codex skills for CATIA and engineering automation" --source . --remote origin --push
```

Expected: GitHub returns `https://github.com/wccjitou-lgtm/my-skills`, adds `origin`, and pushes local `main`.

- [ ] **Step 3: Verify repository metadata and pushed commit**

Run:

```powershell
gh repo view wccjitou-lgtm/my-skills --json nameWithOwner,url,visibility,defaultBranchRef
git ls-remote --heads origin main
git status -sb
```

Expected: `visibility` is `PUBLIC`, default branch is `main`, remote `main` resolves to the local `HEAD`, and the local branch tracks `origin/main` cleanly.

### Task 7: Tag, release, and verify the public download

**Files:**
- External state: annotated tag `v1.0.0`, GitHub Release `v1.0.0`, release asset `catia-visual-replica.zip`.

- [ ] **Step 1: Create and push the annotated tag**

Run:

```powershell
git tag -a v1.0.0 -m "Release catia-visual-replica v1.0.0"
git push origin v1.0.0
```

Expected: remote tag `refs/tags/v1.0.0` is created. If the tag already exists, stop and inspect it; do not move it.

- [ ] **Step 2: Create the GitHub Release with the ZIP asset**

Run:

```powershell
gh release create v1.0.0 'dist\catia-visual-replica.zip#catia-visual-replica.zip' --repo wccjitou-lgtm/my-skills --title "catia-visual-replica v1.0.0" --notes-file 'docs\releases\v1.0.0.md'
```

Expected: GitHub returns a release URL under `/releases/tag/v1.0.0`.

- [ ] **Step 3: Verify release metadata and asset identity**

Run:

```powershell
gh release view v1.0.0 --repo wccjitou-lgtm/my-skills --json url,tagName,isDraft,isPrerelease,assets
```

Expected: `isDraft=false`, `isPrerelease=false`, and exactly one asset named `catia-visual-replica.zip` with positive size.

- [ ] **Step 4: Download through the stable public URL and compare hashes**

Run:

```powershell
$download = Join-Path ([IO.Path]::GetTempPath()) 'catia-visual-replica-v1.0.0-download.zip'
Invoke-WebRequest -Uri 'https://github.com/wccjitou-lgtm/my-skills/releases/latest/download/catia-visual-replica.zip' -OutFile $download
$localHash = (Get-FileHash 'dist\catia-visual-replica.zip' -Algorithm SHA256).Hash
$downloadHash = (Get-FileHash -LiteralPath $download -Algorithm SHA256).Hash
if ($localHash -ne $downloadHash) { throw 'Downloaded release asset hash mismatch' }
Write-Output "PUBLIC_DOWNLOAD_OK=$downloadHash"
Remove-Item -LiteralPath $download -Force
```

Expected: `PUBLIC_DOWNLOAD_OK=<SHA256>` and the downloaded file is removed after comparison.

- [ ] **Step 5: Run the final repository check**

Run:

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
python -m unittest discover -s tests -v
git status -sb
git log --oneline --decorate -3
gh repo view wccjitou-lgtm/my-skills
```

Expected: tests pass, the working tree is clean, `HEAD` is tagged `v1.0.0`, and the repository summary is readable.
