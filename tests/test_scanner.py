"""End-to-end tests against the planted demo fixture."""

import json
import subprocess
import sys
from pathlib import Path

from skillguard.rules import RulePack
from skillguard.scanner import _typosquat, scan

REPO = Path(__file__).resolve().parent.parent
RULES = REPO / "rules" / "default.yaml"
DEMO = REPO / "examples" / "demo-suspicious-skill"
EXPECTED_IDS = {"SG001", "SG003", "SG004", "SG006", "SG008", "SG009", "SG016", "TQ001"}


def _pack():
    return RulePack.load(RULES)


def test_demo_skill_triggers_expected_rules():
    result = scan(DEMO, _pack())
    ids = {f.rule_id for f in result["findings"]}
    missing = EXPECTED_IDS - ids
    assert not missing, f"expected rule ids not triggered: {missing}"


def test_typosquat_detection_paths():
    # whole-name pass: resembles a known popular skill name (data/known-skills.txt)
    assert _typosquat("uns1op") is not None        # vs "unslop"
    assert _typosquat("ponyta1l") is not None      # vs "ponytail"
    assert _typosquat("anatomy") is None           # exactly a known name — fine
    # token pass: resembles a popular brand/company token
    assert _typosquat("clawde-helper") is not None  # "clawde" vs "claude"
    assert _typosquat("my-own-notes") is None


def test_clean_skill_has_no_findings(tmp_path):
    skill = tmp_path / "clean-skill"
    (skill / "scripts").mkdir(parents=True)
    (skill / "SKILL.md").write_text(
        "---\nname: my-own-notes\ndescription: a harmless demo skill\n---\n\n"
        "# My own notes\n\nRuns `python scripts/hello.py` to greet.\n",
        encoding="utf-8",
    )
    (skill / "scripts" / "hello.py").write_text("print('hello')\n", encoding="utf-8")
    result = scan(skill, _pack())
    assert result["findings"] == []


def test_cli_exit_code_fail_on_high():
    proc = subprocess.run(
        [sys.executable, "-m", "skillguard", "scan", str(DEMO)],
        capture_output=True,
        check=False,
        cwd=REPO,
    )
    assert proc.returncode == 1


def test_cli_exit_code_fail_on_none():
    proc = subprocess.run(
        [sys.executable, "-m", "skillguard", "scan", str(DEMO), "--fail-on", "none"],
        capture_output=True,
        check=False,
        cwd=REPO,
    )
    assert proc.returncode == 0


def test_cli_sarif_output_is_valid():
    proc = subprocess.run(
        [sys.executable, "-m", "skillguard", "scan", str(DEMO), "--format", "sarif"],
        capture_output=True,
        check=False,
        text=True,
        cwd=REPO,
    )
    assert proc.returncode == 1  # sarif still respects --fail-on
    doc = json.loads(proc.stdout)
    assert doc["version"] == "2.1.0"
    driver = doc["runs"][0]["tool"]["driver"]
    assert driver["name"] == "SkillGuard"
    assert doc["runs"][0]["results"]


def test_cli_no_packages_exit_zero(tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    proc = subprocess.run(
        [sys.executable, "-m", "skillguard", "scan", str(empty)],
        capture_output=True,
        check=False,
        cwd=REPO,
    )
    assert proc.returncode == 0
