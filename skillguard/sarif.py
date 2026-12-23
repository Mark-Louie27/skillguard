"""SARIF 2.1.0 output for GitHub code scanning / any SARIF viewer."""

from __future__ import annotations

import json

from . import __version__

LEVEL = {"critical": "error", "high": "error", "medium": "warning", "low": "note"}
REPO_URL = "https://github.com/Mark-Louie27/skillguard"


def sarif_report(result, pack):
    rules = []
    seen = set()
    for rule in pack.rules:
        if rule.id in seen:
            continue
        seen.add(rule.id)
        entry = {
            "id": rule.id,
            "name": rule.title,
            "shortDescription": {"text": rule.description or rule.title},
        }
        if rule.references:
            entry["helpUri"] = rule.references[0]
        rules.append(entry)
    if "TQ001" not in seen:
        rules.append(
            {
                "id": "TQ001",
                "name": "Possible typosquat of a popular skill name",
                "shortDescription": {"text": "Skill name resembles a popular ecosystem name."},
            }
        )

    results = []
    for finding in result["findings"]:
        results.append(
            {
                "ruleId": finding.rule_id,
                "level": LEVEL.get(finding.severity, "note"),
                "message": {"text": f"{finding.title}: {finding.snippet}"},
                "locations": [
                    {
                        "physicalLocation": {
                            "artifactLocation": {"uri": finding.path},
                            "region": {"startLine": max(1, finding.line)},
                        }
                    }
                ],
            }
        )

    document = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "SkillGuard",
                        "version": __version__,
                        "informationUri": REPO_URL,
                        "rules": rules,
                    }
                },
                "results": results,
            }
        ],
    }
    return json.dumps(document, indent=2)
