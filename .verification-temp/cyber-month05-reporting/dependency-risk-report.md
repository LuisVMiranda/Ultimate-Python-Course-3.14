# Dependency Risk Report

Approved local dependency files only; findings are review prompts, not proof of compromise.

## Summary

- Findings: 2
- High: 1
- Medium: 1
- Low: 0

## Findings

- `high` `direct_reference_review` `internal-client`: source=https://packages.example.invalid/[PRIVATE]/internal-client.tar.gz?token=[REDACTED] Next: Confirm private index policy and replace tokenized URL.
- `medium` `unpinned_dependency_review` `rich`: rich has no visible version specifier Next: Confirm lockfile or add a documented version policy.
