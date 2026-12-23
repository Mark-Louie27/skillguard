"""Skill package discovery and file collection."""

from __future__ import annotations

import os
import re
from pathlib import Path

SKILL_FILENAMES = ("SKILL.md", "skill.md", "AGENT.md", "agent.md")
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", ".idea", ".vscode", "dist", "build"}
MAX_FILE_BYTES = 512 * 1024

TEXT_SUFFIXES = {
    ".sh", ".bash", ".zsh", ".ksh", ".fish", ".ps1", ".psm1", ".bat", ".cmd",
    ".py", ".pyw", ".js", ".mjs", ".cjs", ".ts", ".jsx", ".tsx", ".rb", ".pl", ".lua",
    ".go", ".rs", ".java", ".c", ".cpp", ".h", ".php", ".sql", ".gradle",
    ".json", ".jsonc", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".conf", ".xml",
    ".md", ".markdown", ".txt", ".csv", ".properties", ".env",
}

ALWAYS_FILES = {
    "skill.md", "agent.md", "readme.md", "package.json", ".env", ".npmrc", ".netrc",
    ".mcp.json", "hooks.json", "plugin.json", "skill.json", "mcp.json",
}


def find_skill_packages(root: Path) -> list:
    """Return directories under *root* that contain a skill manifest (SKILL.md etc.)."""
    root = root.resolve()

    def has_manifest(directory: Path) -> bool:
        return any((directory / name).is_file() for name in SKILL_FILENAMES)

    if has_manifest(root):
        return [root]
    packages = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith("."))
        if any(name in filenames for name in SKILL_FILENAMES):
            packages.append(Path(dirpath))
    return packages


def package_files(pkg: Path) -> list:
    """All scannable text files inside a skill package directory."""
    files = []
    for path in sorted(pkg.rglob("*")):
        if not path.is_file():
            continue
        rel_parts = path.relative_to(pkg).parts
        # skip hidden/ignored directories, but keep files like .env
        if any(part in SKIP_DIRS or part.startswith(".") for part in rel_parts[:-1]):
            continue
        if path.stat().st_size > MAX_FILE_BYTES:
            continue
        if path.suffix.lower() in TEXT_SUFFIXES or path.name.lower() in ALWAYS_FILES:
            files.append(path)
    return files


def manifest_path(pkg: Path):
    """Path to the skill manifest of *pkg*, or None."""
    for name in SKILL_FILENAMES:
        candidate = pkg / name
        if candidate.is_file():
            return candidate
    return None


def skill_name(pkg):
    """Best-effort `name` field from the skill manifest frontmatter."""
    manifest = manifest_path(pkg)
    if manifest is None:
        return None
    text = manifest.read_text(encoding="utf-8", errors="replace")
    block = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not block:
        return None
    for line in block.group(1).splitlines():
        if line.strip().lower().startswith("name:"):
            return line.split(":", 1)[1].strip().strip("'\"")
    return None
