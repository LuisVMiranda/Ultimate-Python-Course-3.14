# 02 - Safe Log Collection and Redaction

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Collect log lines only from an approved workspace.
- Limit file suffixes and file sizes before reading.
- Redact tokens, passwords, and authorization-like values.
- Keep raw evidence separate from shared summaries.
- Test file-boundary behavior with local fixtures.

## 🧠 Layman Explanation

Collecting logs is like collecting documents for a case folder. You do not grab every file in the building. You take the approved folder, check that each page belongs there, and cover private details before sharing copies.

> Mental model: safe log collection is narrow, bounded, and privacy-first.

## 🌍 Why This Matters

Security automation often starts with "read these logs and summarize what changed." That sounds simple, but the script can become risky if it follows paths outside the workspace, reads huge files, or publishes secrets from raw logs.

Professional defenders design collection tools with limits. Limits make tools safer to run, easier to test, and easier to explain during an audit.

## 📚 Concept Walkthrough

| Collection Rule | Why It Exists | Example |
|---|---|---|
| Workspace boundary | Prevent accidental system-wide reads | Only inspect `training-logs/` |
| Suffix allowlist | Avoid reading unrelated files | Accept `.log` and `.txt` only |
| Size limit | Keep runtime predictable | Skip files over 1 MB in beginner tools |
| Redaction | Avoid leaking credentials | Replace `token=...` with `token=[REDACTED]` |
| Sorted reads | Produce stable reports | Process files alphabetically |

Redaction is not encryption. It is a reporting safety step that removes sensitive values from shared output. Raw logs may still need restricted access, short retention, and careful deletion policies.

## 💻 Code Example

```python
from __future__ import annotations

import re
from pathlib import Path


ALLOWED_SUFFIXES = {".log", ".txt"}
MAX_LOG_BYTES = 1_000_000
SECRET_PATTERNS = [
    re.compile(r"(?i)\bauthorization=Bearer\s+\S+"),
    re.compile(r"(?i)\b(token|api_key|password)=\S+"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]+"),
]


def ensure_inside_workspace(workspace: Path, candidate: Path) -> Path:
    root = workspace.resolve()
    resolved = candidate.resolve()
    if resolved != root and root not in resolved.parents:
        raise ValueError("log path must stay inside the approved workspace")
    return resolved


def redact_secrets(line: str) -> str:
    redacted = line
    for pattern in SECRET_PATTERNS:
        redacted = pattern.sub(lambda match: match.group(0).split("=", 1)[0] + "=[REDACTED]" if "=" in match.group(0) else "Bearer [REDACTED]", redacted)
    return redacted


def collect_log_lines(workspace: Path) -> list[str]:
    root = workspace.resolve()
    lines: list[str] = []
    for path in sorted(root.rglob("*")):
        resolved = ensure_inside_workspace(root, path)
        if not resolved.is_file():
            continue
        if resolved.suffix.lower() not in ALLOWED_SUFFIXES:
            continue
        if resolved.stat().st_size > MAX_LOG_BYTES:
            continue
        for line in resolved.read_text(encoding="utf-8").splitlines():
            if line.strip():
                lines.append(redact_secrets(line))
    return lines


demo_root = Path(".verification-temp/cyber-month03-collection")
demo_root.mkdir(parents=True, exist_ok=True)
(demo_root / "auth.log").write_text(
    "2026-05-05T08:00:00+00:00 event=login_failed user=ana token=abc123\n",
    encoding="utf-8",
)

print(collect_log_lines(demo_root))
```

This script reads only approved local log-like files and redacts secrets before returning lines to the rest of the program.

## ⚠️ Common Mistakes

- Reading every file under a drive because "more data is better."
- Treating redaction as a replacement for access control.
- Forgetting that IP addresses and usernames may still be personal data.
- Letting a user supply an output path that overwrites the original logs.
- Using an unbounded loop over huge files in a beginner script.

## 💡 Reminder

The safest log collector is boring: small scope, explicit limits, predictable output, and no surprise file access.

## 🧼 Clean-Code Lens

- Put suffixes and size limits in named constants.
- Keep path validation in one small function.
- Redact before writing shared artifacts.
- Return data from functions instead of printing inside collection logic.
- Make tests create their own fixture folders.

## 🧪 Practice Tasks

1. Add `.jsonl` to the suffix allowlist and explain when that might be useful.
2. Add a `max_lines` parameter so the collector stops after a safe limit.
3. Create a fixture line with `Authorization=Bearer abc123` and confirm it is redacted.
4. Write a test case that proves paths outside the workspace are rejected.

## ✅ Knowledge Check

1. Why should a beginner log collector use a workspace boundary?
2. What is the difference between redaction and encryption?
3. Why is a file-size limit useful for security and performance?
4. Which fields should you avoid copying into shared reports?
5. Why should collection output be stable and sorted?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: authorization, accidental reads, privacy boundary
END

CHECK 2
BEGIN
  CONSIDER: remove visible value, not cryptographic protection
END

CHECK 3
BEGIN
  CONSIDER: memory, runtime, denial-of-service style input
END

CHECK 4
BEGIN
  CONSIDER: tokens, passwords, usernames, IPs, session identifiers
END

CHECK 5
BEGIN
  CONSIDER: reproducible reports, easier tests, review consistency
END
```

## 🔗 Resources

- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `re`](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 `io`](https://docs.python.org/3.14/library/io.html)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## 🧭 Takeaways

- Safe collection starts with authorization and narrow file boundaries.
- Redaction protects shared summaries from obvious secret leakage.
- Size, suffix, and sorting rules make log tools safer and easier to test.
