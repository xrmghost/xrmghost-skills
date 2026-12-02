"""Offline regression fixtures for the structural validator adopted in ADR 0001."""
import json
import os
import subprocess
import warnings
from pathlib import Path

import pytest


def validate(tmp_path, frontmatter, body="# Fixture\n\nLocal instructions.\n"):
    skill = tmp_path / "contract-fixture"
    skill.mkdir()
    (skill / "SKILL.md").write_text(f"---\n{frontmatter}\n---\n\n{body}")
    result = subprocess.run(
        [os.environ["VALIDATOR"], "validate", "structure", "-o", "json", str(skill)],
        capture_output=True, text=True, timeout=15, check=False,
    )
    return result.returncode, json.loads(result.stdout)


VALID = 'name: contract-fixture\ndescription: "Use when validating a local contract fixture."'


def test_valid_skill(tmp_path):
    warnings.warn("R2-L10 intentional new warning", UserWarning)
    code, report = validate(tmp_path, VALID)
    assert code == 0
    assert report["errors"] == report["warnings"] == 0


@pytest.mark.parametrize("frontmatter", [
    'description: "Use when validating a fixture."',
    'name: contract-fixture\ndescription: ""',
    'name: [invalid, name]\ndescription: "Use when validating a fixture."',
])
def test_invalid_frontmatter_is_rejected(tmp_path, frontmatter):
    code, report = validate(tmp_path, frontmatter)
    assert code != 0
    assert report["errors"] > 0


def test_missing_local_reference_is_rejected(tmp_path):
    code, report = validate(tmp_path, VALID, "# Fixture\n\n[Missing](references/missing.md)\n")
    assert code != 0
    assert report["errors"] > 0


def test_new_size_warning_is_reported(tmp_path):
    code, report = validate(tmp_path, VALID, "# Fixture\n\n" + "instruction " * 7000)
    assert code == 2
    assert report["errors"] == 0
    assert report["warnings"] > 0


def test_repository_manifests_are_consistent():
    root = Path(__file__).resolve().parents[2]
    plugin = json.loads((root / ".claude-plugin/plugin.json").read_text())
    market = json.loads((root / ".claude-plugin/marketplace.json").read_text())
    assert plugin["name"] == "xrmghost"
    assert plugin["version"]
    assert any(item["name"] == plugin["name"] for item in market["plugins"])
