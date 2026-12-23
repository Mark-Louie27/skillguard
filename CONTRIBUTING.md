# Contributing rules

Rules are data in `rules/default.yaml` — you never touch the engine.

1. **One behavior per rule.** If a rule fires on too many unrelated things, split it.
2. **Severity guide**
   - `critical` — direct remote code execution or credential theft
   - `high` — credential access, exfiltration, persistence, prompt injection
   - `medium` — risky hygiene (unpinned installs, wildcard hooks, typosquats)
   - `low` — informational
3. **Write the pattern, then prove it.** Add a fixture line to
   `examples/demo-suspicious-skill/` and assert the rule id in
   `tests/test_scanner.py` (`EXPECTED_IDS`).
4. **Keep findings explainable.** The report shows file, line and snippet —
   a maintainer must be able to read the matched line and understand the flag.
5. **Grow the typosquat corpus.** Append real popular skill names (lowercase,
   one per line) to `skillguard/data/known-skills.txt`.

Suppressions / feedback are tracked by keeping the rule ids stable (`SGxxx`, `TQxxx`).
