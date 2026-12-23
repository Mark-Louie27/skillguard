"""Command line entry point."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from . import __version__
from .models import SEVERITY_ORDER
from .report import json_report, text_report
from .rules import RulePack
from .sarif import sarif_report
from .scanner import scan


def default_rules_path():
    override = os.environ.get("SKILLGUARD_RULES")
    if override:
        return Path(override)
    bundled = Path(__file__).resolve().parent.parent / "rules" / "default.yaml"
    return bundled if bundled.is_file() else None


def build_parser():
    parser = argparse.ArgumentParser(
        prog="skillguard",
        description="Static security scanner for AI agent skills, plugins and MCP configs.",
    )
    parser.add_argument("--version", action="version", version=f"skillguard {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    scan_parser = sub.add_parser("scan", help="scan a directory for skill packages")
    scan_parser.add_argument("path", nargs="?", default=".", help="directory to scan (default: cwd)")
    scan_parser.add_argument("--rules", default=None, help="rule pack YAML (default: bundled default.yaml)")
    scan_parser.add_argument("--format", choices=("text", "json", "sarif"), default="text")
    scan_parser.add_argument("--output", default=None, help="write the report to a file instead of stdout")
    scan_parser.add_argument(
        "--fail-on",
        choices=("low", "medium", "high", "critical", "none"),
        default="high",
        help="exit non-zero when findings reach this severity",
    )
    scan_parser.add_argument("--no-color", action="store_true")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)

    rules_path = Path(args.rules) if args.rules else default_rules_path()
    if rules_path is None or not Path(rules_path).is_file():
        print("skillguard: rule pack not found — pass --rules or set SKILLGUARD_RULES", file=sys.stderr)
        return 2

    target = Path(args.path)
    if not target.exists():
        print(f"skillguard: path does not exist: {target}", file=sys.stderr)
        return 2

    pack = RulePack.load(rules_path)
    result = scan(target, pack)

    if args.format == "sarif":
        output = sarif_report(result, pack)
    elif args.format == "json":
        output = json_report(result)
    else:
        color = not args.no_color and sys.stdout.isatty() and args.output is None
        output = text_report(result, color=color)

    if args.output:
        Path(args.output).write_text(output + "\n", encoding="utf-8")
        total = len(result["findings"])
        print(f"skillguard: wrote {args.output} ({total} finding(s))", file=sys.stderr)
    else:
        print(output)

    if not result["packages"]:
        print(
            "skillguard: no skill packages found (directories containing SKILL.md) — nothing scanned",
            file=sys.stderr,
        )

    if args.fail_on != "none":
        threshold = SEVERITY_ORDER[args.fail_on]
        if any(SEVERITY_ORDER[f.severity] >= threshold for f in result["findings"]):
            return 1
    return 0
