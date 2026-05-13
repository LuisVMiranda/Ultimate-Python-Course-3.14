# 05 - Permission Risk Review And Safe Remediation Plans

## ðŸŽ¯ Learning Outcomes

By the end of this lesson, you will be able to:

- Identify filesystem permission risks without changing files.
- Flag world-writable files and secret-looking names.
- Explain why remediation should be planned before it is applied.
- Create a safe action plan for human review.
- Test risk rules with local fixtures.

## ðŸ§  Layman Explanation

Finding a risky permission is like noticing a door has been left unlocked. A responsible inspector writes down the location, the risk, and the suggested fix. They do not start changing locks without approval, because the door may belong to another team or serve a special purpose.

In DevOps work, the same rule applies. A script can detect likely risk. A human-reviewed plan decides what should change.

> Mental model: audit tools find evidence; remediation tools need approval, rollback thinking, and ownership.

## ðŸŒ Why This Matters

Permissions protect configuration, logs, deploy artifacts, scripts, credentials, and generated reports. Wrong permissions can expose secrets or allow unexpected modification. At the same time, automatic fixes can break services if they remove access that an application needs.

This is why professional automation separates three phases:

| Phase | What Happens | Output |
|---|---|---|
| Inspect | Read metadata and names. | Evidence records |
| Plan | Decide suggested changes. | Reviewable remediation plan |
| Apply | Change files only after approval. | Change log and rollback notes |

This month stays in the inspect and plan phases.

## ðŸ“š Concept Walkthrough

| Risk Signal | Why It Matters | Safe Response |
|---|---|---|
| World-writable file | Any local user may modify it. | Flag for owner review. |
| Secret-looking filename | May contain credentials or tokens. | Avoid reading contents; restrict report details. |
| Executable in upload folder | May indicate unsafe deployment path. | Flag for security review. |
| Oversized log | May fill disk or hide repeated errors. | Suggest rotation or retention review. |
| Symlink in config area | May point outside intended scope. | Review target before trusting it. |

## ðŸ’» Code Example

This example builds a review plan from metadata-like records. It does not call `chmod()` or mutate files.

```python
from __future__ import annotations

from dataclasses import dataclass, asdict
import json
import stat
import unittest


SECRET_HINTS = ("secret", "token", "password", "credential", ".env")


@dataclass(frozen=True)
class AuditRecord:
    relative_path: str
    kind: str
    permission_mode: int
    size_bytes: int
    is_symlink: bool


@dataclass(frozen=True)
class ReviewFinding:
    relative_path: str
    severity: str
    rule: str
    evidence: str
    suggested_action: str


def has_world_write(permission_mode: int) -> bool:
    return bool(stat.S_IMODE(permission_mode) & stat.S_IWOTH)


def looks_secret_named(path_text: str) -> bool:
    lowered = path_text.lower()
    return any(hint in lowered for hint in SECRET_HINTS)


def review_record(record: AuditRecord, large_file_threshold: int) -> list[ReviewFinding]:
    findings: list[ReviewFinding] = []
    if has_world_write(record.permission_mode):
        findings.append(ReviewFinding(
            relative_path=record.relative_path,
            severity="high",
            rule="world-writable",
            evidence=f"mode={oct(stat.S_IMODE(record.permission_mode))}",
            suggested_action="Review owner and narrow write permission if the service does not require it.",
        ))
    if looks_secret_named(record.relative_path):
        findings.append(ReviewFinding(
            relative_path=record.relative_path,
            severity="medium",
            rule="secret-looking-name",
            evidence="path name contains a sensitive keyword",
            suggested_action="Do not read contents; confirm storage location and access policy.",
        ))
    if record.is_symlink:
        findings.append(ReviewFinding(
            relative_path=record.relative_path,
            severity="medium",
            rule="symlink-present",
            evidence="entry is a symbolic link",
            suggested_action="Review target before trusting scope or permissions.",
        ))
    if record.size_bytes > large_file_threshold:
        findings.append(ReviewFinding(
            relative_path=record.relative_path,
            severity="low",
            rule="large-file",
            evidence=f"size_bytes={record.size_bytes}",
            suggested_action="Review retention, rotation, or artifact cleanup policy.",
        ))
    return findings


class ReviewTests(unittest.TestCase):
    def test_world_writable_file_is_flagged(self) -> None:
        record = AuditRecord("uploads/tmp.txt", "file", 0o666, 20, False)
        findings = review_record(record, large_file_threshold=1000)
        self.assertEqual(findings[0].rule, "world-writable")

    def test_secret_named_file_does_not_need_content_reading(self) -> None:
        record = AuditRecord("config/service-token.txt", "file", 0o600, 12, False)
        findings = review_record(record, large_file_threshold=1000)
        self.assertEqual(findings[0].rule, "secret-looking-name")
        self.assertIn("Do not read contents", findings[0].suggested_action)

    def test_review_plan_is_json_ready(self) -> None:
        record = AuditRecord("logs/app.log", "file", 0o644, 5000, False)
        findings = review_record(record, large_file_threshold=100)
        payload = json.dumps([asdict(item) for item in findings], sort_keys=True)
        self.assertIn("large-file", payload)


if __name__ == "__main__":
    unittest.main()
```

## âš ï¸ Common Mistakes

| Mistake | Risk | Better Choice |
|---|---|---|
| Reading secret-looking files to "confirm" | The audit may expose secrets. | Flag by name and metadata first. |
| Auto-fixing permissions in an audit | Services may break without rollback. | Produce a plan for review. |
| Reporting only "bad file" | The finding is not actionable. | Include rule, evidence, severity, and suggested action. |
| Treating every large file as a bug | Some artifacts are expected. | Compare against a team-approved threshold. |

## ðŸ’¡ Reminder

Detection is not authorization. A script that can find a risky permission does not automatically have permission to change it.

## ðŸ§¼ Clean-Code Lens

- Make each risk rule a small function.
- Include enough evidence for review without reading private content.
- Keep severity labels consistent.
- Make suggested actions reviewable, not automatic.
- Write tests for every rule so future edits do not silently weaken the audit.

## ðŸ§ª Practice Tasks

1. Add a rule that flags executable files under an `uploads/` path.
2. Add a `rule_id` field so reports can be tracked across versions.
3. Write tests proving secret-looking files are flagged without opening them.

## âœ… Knowledge Check

1. Why should remediation be separate from inspection?
2. What does world-writable mean at a high level?
3. Why is a secret-looking filename enough to create a finding?
4. What fields make a finding actionable?
5. Why should permission rules be tested?

## ðŸ”‘ Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: path prefix, executable bit, ReviewFinding
END

TASK 2
BEGIN
  CONSIDER: stable string id, report schema, future comparisons
END

TASK 3
BEGIN
  CONSIDER: AuditRecord only, no file open call, finding rule assertion
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: approval, other-write bit, avoid content exposure, rule/evidence/severity/action, regression safety
END
```

## ðŸ”— Resources

- [Python 3.14 stat documentation](https://docs.python.org/3.14/library/stat.html)
- [Python 3.14 pathlib documentation: permissions and ownership](https://docs.python.org/3.14/library/pathlib.html#permissions-and-ownership)
- [Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)

## ðŸ§­ Takeaways

- Permission review is a security and reliability task.
- Audit scripts should avoid reading secret contents.
- Findings need evidence and suggested review actions.
- Automatic remediation belongs in a separate, approved workflow.
