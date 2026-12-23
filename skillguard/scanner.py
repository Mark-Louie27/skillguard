"""Scan orchestration: find packages, scan files, run structural checks."""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

from .loader import find_skill_packages, manifest_path, package_files, skill_name
from .models import SEVERITY_ORDER, Finding
from .rules import RulePack

POPULAR_NAMES = [
    "claude", "anthropic", "openai", "codex", "cursor", "copilot", "gemini",
    "grok", "kimi", "deepseek", "qwen", "ollama", "langchain", "crewai",
    "autogen", "llama", "glm", "openclaw", "openhands", "aider", "cline",
    "windsurf", "firecrawl", "langfuse",
]
MIN_TOKEN_LEN = 4
MAX_EDIT_DISTANCE = 2


def _load_known_names():
    """Popular skill names observed in real marketplaces/registries."""
    path = Path(__file__).resolve().parent / "data" / "known-skills.txt"
    if not path.is_file():
        return []
    names = []
    for line in path.read_text(encoding="utf-8").splitlines():
        name = line.strip().lower()
        if name and not name.startswith("#"):
            names.append(name)
    return names


KNOWN_SKILL_NAMES = _load_known_names()


def _levenshtein(a, b):
    if len(a) < len(b):
        a, b = b, a
    previous = list(range(len(b) + 1))
    for i, char_a in enumerate(a, 1):
        current = [i]
        for j, char_b in enumerate(b, 1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (char_a != char_b)))
        previous = current
    return previous[-1]


def _typosquat(name):
    """Return (matched_name, distance) when *name* looks like a typosquat, else None.

    Two passes: whole name against known popular skill names (data/known-skills.txt),
    then each name token against popular brand/company names.
    """
    low = (name or "").lower()
    for known in KNOWN_SKILL_NAMES:
        distance = _levenshtein(low, known)
        if 0 < distance <= MAX_EDIT_DISTANCE:
            return known, distance
    tokens = [t for t in re.split(r"[-_]", low) if len(t) >= MIN_TOKEN_LEN]
    best = None
    for token in tokens:
        for popular in POPULAR_NAMES:
            distance = _levenshtein(token, popular)
            if 0 < distance <= MAX_EDIT_DISTANCE and (best is None or distance < best[1]):
                best = (popular, distance)
    return best


def scan(root, pack: RulePack) -> dict:
    """Scan *root* for skill packages and return a result dict."""
    root = Path(root).resolve()
    packages = []
    all_findings = []
    for pkg in find_skill_packages(root):
        name = skill_name(pkg)
        pkg_findings = []
        for file in package_files(pkg):
            try:
                text = file.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            rel = file.relative_to(root).as_posix()
            pkg_findings.extend(pack.scan_text(rel, file.name, text))
        guess = _typosquat(name or "")
        if guess:
            manifest = manifest_path(pkg)
            rel = (manifest or pkg).relative_to(root).as_posix()
            pkg_findings.append(
                Finding(
                    rule_id="TQ001",
                    title="Possible typosquat of a popular skill name",
                    severity="medium",
                    path=rel,
                    line=1,
                    snippet=f'"{name}" resembles popular "{guess[0]}" (edit distance {guess[1]})',
                )
            )
        try:
            pkg_rel = pkg.relative_to(root).as_posix()
        except ValueError:
            pkg_rel = "."
        packages.append({"dir": pkg_rel or ".", "name": name, "findings": pkg_findings})
        all_findings.extend(pkg_findings)

    all_findings.sort(key=lambda f: (-SEVERITY_ORDER.get(f.severity, 0), f.path, f.line))
    counts = Counter(f.severity for f in all_findings)
    return {
        "root": str(root),
        "packages": packages,
        "findings": all_findings,
        "counts": dict(counts),
    }
