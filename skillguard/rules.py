"""Rule pack loading and the matching engine."""

from __future__ import annotations

import fnmatch
import re

import yaml

from .models import Finding, Rule


class RulePack:
    """A compiled set of rules loaded from a YAML pack."""

    def __init__(self, rules):
        self.rules = rules

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as fh:
            data = yaml.safe_load(fh) or {}
        rules = []
        for raw in data.get("rules", []):
            patterns = []
            for spec in raw.get("match", []):
                patterns.append({
                    "files": spec.get("files", ["*"]),
                    "regex": re.compile(spec["pattern"]),
                })
            rules.append(
                Rule(
                    id=str(raw["id"]),
                    title=str(raw["title"]),
                    description=str(raw.get("description", "")),
                    severity=str(raw.get("severity", "medium")),
                    references=list(raw.get("references", [])),
                    patterns=patterns,
                )
            )
        return cls(rules)

    def scan_text(self, rel_path, filename, text):
        """Run every rule over one file's content; returns Finding list."""
        findings = []
        for rule in self.rules:
            seen_lines = set()
            for spec in rule.patterns:
                globs = spec["files"]
                if not any(fnmatch.fnmatch(filename, g) or fnmatch.fnmatch(rel_path, g) for g in globs):
                    continue
                for match in spec["regex"].finditer(text):
                    line = text.count("\n", 0, match.start()) + 1
                    if line in seen_lines:
                        continue
                    seen_lines.add(line)
                    lines = text.splitlines()
                    raw_line = lines[line - 1].strip() if lines else ""
                    findings.append(
                        Finding(
                            rule_id=rule.id,
                            title=rule.title,
                            severity=rule.severity,
                            path=rel_path,
                            line=line,
                            snippet=raw_line[:160],
                        )
                    )
        return findings
