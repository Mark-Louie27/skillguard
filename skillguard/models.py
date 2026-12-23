"""Core data structures."""

from __future__ import annotations

from dataclasses import dataclass, field

SEVERITY_ORDER = {"low": 0, "medium": 1, "high": 2, "critical": 3}
SEVERITY_LABELS = {"critical": "CRITICAL", "high": "HIGH", "medium": "MEDIUM", "low": "LOW"}


@dataclass
class Rule:
    """One detection rule loaded from a YAML pack."""

    id: str
    title: str
    description: str = ""
    severity: str = "medium"
    references: list = field(default_factory=list)
    # each entry: {"files": [glob], "regex": compiled_pattern}
    patterns: list = field(default_factory=list)


@dataclass
class Finding:
    """One detection: a rule that fired at a specific file and line."""

    rule_id: str
    title: str
    severity: str
    path: str
    line: int
    snippet: str
