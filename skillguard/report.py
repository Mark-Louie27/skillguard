"""Human-readable and JSON report rendering."""

from __future__ import annotations

import json

from .models import SEVERITY_LABELS

COLORS = {
    "critical": "\033[1;91m",
    "high": "\033[91m",
    "medium": "\033[93m",
    "low": "\033[96m",
}
RESET = "\033[0m"


def _finding_dict(finding):
    return {
        "rule_id": finding.rule_id,
        "title": finding.title,
        "severity": finding.severity,
        "path": finding.path,
        "line": finding.line,
        "snippet": finding.snippet,
    }


def text_report(result, color=False):
    out = []
    out.append("SkillGuard — static security scan for AI agent skills")
    out.append(f"root: {result['root']}")
    names = ", ".join(p["name"] or p["dir"] for p in result["packages"]) or "none"
    out.append(f"packages: {len(result['packages'])} ({names})")
    out.append("")
    if not result["findings"]:
        out.append("No findings.")
    for finding in result["findings"]:
        severity = SEVERITY_LABELS.get(finding.severity, "NOTE")
        head = f"{severity:<9}{finding.rule_id:<8}{finding.title}"
        if color:
            head = COLORS.get(finding.severity, "") + head + RESET
        out.append(head)
        out.append(f"         {finding.path}:{finding.line}")
        snippet = finding.snippet if len(finding.snippet) <= 140 else finding.snippet[:137] + "..."
        out.append(f"         {snippet}")
        out.append("")
    counts = result["counts"]
    total = len(result["findings"])
    out.append(
        "Summary: {} finding(s) — critical {}, high {}, medium {}, low {}".format(
            total,
            counts.get("critical", 0),
            counts.get("high", 0),
            counts.get("medium", 0),
            counts.get("low", 0),
        )
    )
    return "\n".join(out)


def json_report(result):
    payload = {
        "root": result["root"],
        "counts": result["counts"],
        "packages": [
            {"dir": p["dir"], "name": p["name"], "findings": [_finding_dict(f) for f in p["findings"]]}
            for p in result["packages"]
        ],
        "findings": [_finding_dict(f) for f in result["findings"]],
    }
    return json.dumps(payload, indent=2)
