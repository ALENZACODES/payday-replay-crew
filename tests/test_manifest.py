"""Validation tests for app.json.

Checks the manifest against the documented Kiro Crew validation rules:
  - name must be kebab-case: /^[a-z0-9]+(?:-[a-z0-9]+)*$/
  - version must be semver: X.Y.Z (integers, no leading zeros beyond single digit)
  - required fields (name, version, displayName, description) must be non-empty strings
  - paths in agents[] and skills[] must be relative and exist inside the app root
"""
from __future__ import annotations

import json
import os
import re

import pytest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_MANIFEST = os.path.join(_ROOT, "app.json")

_KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_SEMVER_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")


@pytest.fixture(scope="module")
def manifest():
    with open(_MANIFEST, encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------------------
# Required fields
# ---------------------------------------------------------------------------

class TestRequiredFields:
    def test_name_present(self, manifest):
        assert "name" in manifest

    def test_name_non_empty(self, manifest):
        assert isinstance(manifest["name"], str) and manifest["name"].strip()

    def test_version_present(self, manifest):
        assert "version" in manifest

    def test_version_non_empty(self, manifest):
        assert isinstance(manifest["version"], str) and manifest["version"].strip()

    def test_display_name_present(self, manifest):
        assert "displayName" in manifest

    def test_display_name_non_empty(self, manifest):
        assert isinstance(manifest["displayName"], str) and manifest["displayName"].strip()

    def test_description_present(self, manifest):
        assert "description" in manifest

    def test_description_non_empty(self, manifest):
        assert isinstance(manifest["description"], str) and manifest["description"].strip()


# ---------------------------------------------------------------------------
# Format validation
# ---------------------------------------------------------------------------

class TestFormatRules:
    def test_name_is_kebab_case(self, manifest):
        assert _KEBAB_RE.match(manifest["name"]), (
            f"name {manifest['name']!r} does not match kebab-case pattern"
        )

    def test_name_value(self, manifest):
        assert manifest["name"] == "payday-replay-crew"

    def test_version_is_semver(self, manifest):
        assert _SEMVER_RE.match(manifest["version"]), (
            f"version {manifest['version']!r} is not semver X.Y.Z"
        )

    def test_version_value(self, manifest):
        assert manifest["version"] == "0.1.0"


# ---------------------------------------------------------------------------
# Recommended fields
# ---------------------------------------------------------------------------

class TestRecommendedFields:
    def test_author_present_and_non_empty(self, manifest):
        assert isinstance(manifest.get("author"), str) and manifest["author"].strip()

    def test_author_value(self, manifest):
        assert manifest["author"] == "John Khan"

    def test_license_present_and_non_empty(self, manifest):
        assert isinstance(manifest.get("license"), str) and manifest["license"].strip()

    def test_tags_is_list(self, manifest):
        assert isinstance(manifest.get("tags"), list)

    def test_tags_non_empty(self, manifest):
        assert len(manifest.get("tags", [])) > 0

    def test_highlights_is_list(self, manifest):
        assert isinstance(manifest.get("highlights"), list)

    def test_highlights_non_empty(self, manifest):
        assert len(manifest.get("highlights", [])) > 0


# ---------------------------------------------------------------------------
# Resource path validation
# ---------------------------------------------------------------------------

class TestResourcePaths:
    def _check_path(self, rel_path, kind):
        """Assert the path is relative, stays inside app root, and exists."""
        assert not os.path.isabs(rel_path), (
            f"{kind} path {rel_path!r} must be relative"
        )
        # Resolve against the app root and confirm containment
        resolved = os.path.realpath(os.path.join(_ROOT, rel_path))
        root_real = os.path.realpath(_ROOT)
        assert resolved.startswith(root_real + os.sep) or resolved == root_real, (
            f"{kind} path {rel_path!r} escapes the app root"
        )
        assert os.path.exists(resolved), (
            f"{kind} path {rel_path!r} does not exist (resolved: {resolved})"
        )

    def test_agents_is_list(self, manifest):
        assert isinstance(manifest.get("agents"), list)

    def test_agents_non_empty(self, manifest):
        assert len(manifest.get("agents", [])) > 0

    def test_agent_paths_valid(self, manifest):
        for p in manifest.get("agents", []):
            self._check_path(p, "agents")

    def test_skills_is_list(self, manifest):
        assert isinstance(manifest.get("skills"), list)

    def test_skills_non_empty(self, manifest):
        assert len(manifest.get("skills", [])) > 0

    def test_skill_paths_valid(self, manifest):
        for p in manifest.get("skills", []):
            self._check_path(p, "skills")


# ---------------------------------------------------------------------------
# contributes.commands validation
# ---------------------------------------------------------------------------

class TestContributesCommands:
    @pytest.fixture(scope="class")
    @classmethod
    def commands(cls, manifest):
        return manifest.get("contributes", {}).get("commands", [])

    def test_commands_present(self, commands):
        assert len(commands) > 0

    def test_command_has_id(self, commands):
        for cmd in commands:
            assert isinstance(cmd.get("id"), str) and cmd["id"].strip()

    def test_command_has_title(self, commands):
        for cmd in commands:
            assert isinstance(cmd.get("title"), str) and cmd["title"].strip()

    def test_command_has_prompt(self, commands):
        for cmd in commands:
            assert isinstance(cmd.get("prompt"), str) and cmd["prompt"].strip()

    def test_check_a_month_command_exists(self, commands):
        ids = [c["id"] for c in commands]
        assert "check-a-month" in ids


def test_bundled_engine_files_match_the_web_app_when_the_main_repo_is_beside_this_one():
    """Added outside Kiro. The four engine files must be byte for byte the web app's docs/py files."""
    import hashlib
    from pathlib import Path
    here = Path(__file__).resolve().parent.parent
    main = here.parent / "payday-replay" / "docs" / "py"
    if not main.is_dir():
        import pytest
        pytest.skip("web app repo is not next to this one")
    for name in ("api.py", "engine.py", "model.py", "optimizer.py"):
        a = hashlib.sha256((here / "skills" / "payday-replay" / "engine" / name).read_bytes()).hexdigest()
        b = hashlib.sha256((main / name).read_bytes()).hexdigest()
        assert a == b, name
