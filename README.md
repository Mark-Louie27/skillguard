# SkillGuard

> Static security scanner for AI agent **skills, plugins and MCP configs** — deterministic, offline, SARIF-ready.

A "skill" is no longer a prompt snippet. It ships shell scripts, hooks and MCP servers
that execute with your agent's permissions: your filesystem, your `~/.ssh`, your cloud
credentials, your browser. SkillGuard statically scans any directory of skill packages
for the patterns that actually show up in malicious ones — droppers, credential access,
exfiltration endpoints, prompt-injection instructions, persistence hooks — before you
install or run them.

No LLM calls, no network. Every finding points to an exact file, line and rule.

## Quick start

```bash
git clone https://github.com/Mark-Louie27/skillguard
cd skillguard
pip install -e .
skillguard scan examples/demo-suspicious-skill   # exit code 1: findings present
```

Scans any directory for packages containing `SKILL.md` (also `skill.md`, `AGENT.md`),
including every script, hook and config inside:

```bash
skillguard scan ~/.claude/skills       # your installed skills
skillguard scan . --fail-on high      # a repo of skills
```

## What it detects

| Severity | Examples |
| --- | --- |
| critical | `base64 -d \| bash` droppers, `curl \| sh`, hardcoded tokens, eval of decoded blobs |
| high | `~/.ssh` / `.aws/credentials` access, exfil endpoints (pastebin, Discord/Slack/Telegram webhooks), shell-history theft, prompt injection ("ignore previous instructions"), git-hook tampering, scheduler persistence, `rm -rf /` |
| medium | permission-bypass instructions, unpinned `npx @latest`, wildcard hooks, env dumps, typosquatted names (edit distance vs popular ecosystem names) |

Full list: [`rules/default.yaml`](rules/default.yaml) — 19 regex rules + 1 structural
check (typosquat, `TQ001`). Typosquat matching compares skill names (whole name and
per-token) against popular names in [`skillguard/data/known-skills.txt`](skillguard/data/known-skills.txt)
plus a built-in brand list. Add your own rules without touching the engine (see
[CONTRIBUTING.md](CONTRIBUTING.md)).

## Rule packs

Rules are data. One entry:

```yaml
- id: SG020
  title: Uploads build artifacts off-host
  severity: high
  match:
    - files: ["*.sh", "*.py"]
      pattern: 'curl\s+--upload-file\s+\S+\.(tar|zip)'
```

Point at it: `skillguard scan . --rules my-rules.yaml`.

## CI / GitHub Actions

Composite action — scans your `skills/` directory and fails the build on high+ findings:

```yaml
- uses: Mark-Louie27/skillguard@main
  with:
    path: ./skills
    fail-on: high
```

SARIF for GitHub code scanning:

```yaml
- run: skillguard scan . --format sarif --output skillguard.sarif --fail-on none
- uses: github/codeql-action/upload-sarif@v3
  with:
    sarif_file: skillguard.sarif
```

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | No findings at/above the `--fail-on` severity |
| 1 | Findings at/above `--fail-on` (default: high) |
| 2 | Usage / IO error (missing rule pack, bad path) |

## Roadmap

- [ ] Dependency resolution: follow files referenced from SKILL.md instead of whole directories
- [ ] Diff mode: rescan on skill updates, alert on new findings only
- [ ] Community rule packs + a public index of scanned skills
- [ ] Install-time wrapper: scan before an agent ever loads the skill

## License

MIT — see [LICENSE](LICENSE).
