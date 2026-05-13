# Month 03: Linux And Filesystem Operations

## ðŸŽ¯ Month Goal

By the end of this month, you will be able to inspect a Linux-like server filesystem with Python, explain what the audit evidence means, and produce a safe report without changing real system files.

Month 01 taught runtime context. Month 02 taught configuration and secrets. Month 03 connects those skills to the operating-system layer where DevOps work often starts: paths, permissions, ownership, disk usage, and bounded scans.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Linux filesystem mental models | Explain server directories, absolute paths, relative paths, and audit scope. |
| 2 | Metadata and permissions | Read file type, size, mode, owner, group, and timestamps safely. |
| 3 | Bounded scans and report contracts | Walk directories with limits, skip risky paths, and summarize findings. |
| 4 | Server audit script capstone | Build and test a read-only audit tool with JSON evidence. |

## Lessons

1. `01-linux-filesystem-mental-models.md`
2. `02-paths-permissions-ownership-and-metadata.md`
3. `03-bounded-directory-scans-and-scope-control.md`
4. `04-disk-usage-size-budgets-and-report-contracts.md`
5. `05-permission-risk-review-and-safe-remediation-plans.md`
6. `06-server-audit-script-capstone.md`

## Capstone

Build a read-only server audit script for a small operations team. The tool will:

- accept an explicit audit root;
- reject paths outside the approved workspace;
- collect path, type, size, permission, owner, group, and modification evidence;
- flag risky names and world-writable files;
- limit scan depth and entry count;
- estimate disk and project-size pressure;
- write a deterministic JSON report;
- include tests with fake filesystem fixtures.

## Quality Gates

- Learner can explain why server filesystem automation must start read-only.
- Learner can distinguish path text from actual filesystem access.
- Learner can read metadata without following unsafe assumptions about platform support.
- Learner can bound directory scans for performance and safety.
- Learner can identify permission risks without applying changes automatically.
- Learner can test audit behavior without scanning a real machine.
