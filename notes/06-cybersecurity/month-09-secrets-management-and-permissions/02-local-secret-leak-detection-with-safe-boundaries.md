# 02 - Local Secret Leak Detection With Safe Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why leak detection needs scope limits.
- Scan approved local files without crossing workspace boundaries.
- Detect likely secret patterns while avoiding raw-value reports.
- Apply extension allowlists and file-size limits.
- Write deterministic tests for secret-pattern detection.

## 🧠 Layman Explanation

A secret scanner is like checking your own desk before leaving the office. You look for keys, badges, and private notes in places you are responsible for. You do not search other people's drawers.

In Python, that means a beginner scanner should read only approved local training files, skip risky locations, stop at size limits, and report redacted evidence.

> Mental model: scan only where you are allowed, and report only what others are allowed to see.

## 🌍 Why This Matters

Secret leaks often happen in ordinary files: `.env` files, example configs, shell history snippets, copied error logs, JSON fixtures, CI YAML, and README samples. A defensive workflow can catch likely problems before code review or before a support bundle leaves a machine.

The goal is prevention. This lesson does not teach stealing credentials, bypassing secret stores, or searching machines without consent.

## 📚 Concept Walkthrough

| Control | Why It Exists | Example |
|---|---|---|
| Workspace boundary | Prevent scanning outside approved scope | Require every path to stay under a chosen folder |
| Extension allowlist | Avoid binary files and unrelated data | Scan `.py`, `.env`, `.json`, `.toml`, `.yaml`, `.md` |
| Size limit | Prevent slow or memory-heavy reads | Skip files above a training threshold |
| Directory skips | Avoid dependency and VCS internals | Skip `.git`, `.venv`, `node_modules`, caches |
| Redaction | Avoid spreading the leak | Show key name and location, not raw value |

A scanner should be boring and predictable. It should not crawl the whole disk, follow surprise links, or produce dramatic claims.

## 💻 Code Example

```python
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


ALLOWED_SUFFIXES = {".env", ".py", ".json", ".toml", ".yaml", ".yml", ".md"}
SKIP_DIRS = {".git", ".venv", "__pycache__", "node_modules"}
MAX_BYTES = 20_000
PATTERNS = {
    "api_key": re.compile(r"(?i)\b(api[_-]?key)\s*=\s*['\"]?([a-z0-9_\-]{12,})"),
    "token": re.compile(r"(?i)\b(token)\s*=\s*['\"]?([a-z0-9._\-]{16,})"),
    "password": re.compile(r"(?i)\b(password)\s*=\s*['\"]?([^\s'\"]{8,})"),
}


def workspace_temp_base() -> Path:
    base = Path.cwd() / ".verification-temp" / "month09-secret-scan-demo"
    base.mkdir(parents=True, exist_ok=True)
    return base


@dataclass(frozen=True)
class LeakFinding:
    path: str
    line: int
    kind: str
    evidence: str


def ensure_inside(root: Path, candidate: Path) -> Path:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    if resolved_candidate != resolved_root and resolved_root not in resolved_candidate.parents:
        raise ValueError("scan path must stay inside the approved workspace")
    return resolved_candidate


def redact_line(line: str) -> str:
    return re.sub(r"=\s*['\"]?[^'\"\s]+", "= [REDACTED]", line.strip())


def iter_scannable_files(root: Path) -> list[Path]:
    root = root.resolve()
    files: list[Path] = []
    for path in root.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if not path.is_file() or path.suffix.lower() not in ALLOWED_SUFFIXES:
            continue
        if path.stat().st_size > MAX_BYTES:
            continue
        files.append(path)
    return sorted(files)


def scan_file(path: Path, root: Path) -> list[LeakFinding]:
    path = ensure_inside(root, path)
    findings: list[LeakFinding] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
        for kind, pattern in PATTERNS.items():
            if pattern.search(line):
                findings.append(LeakFinding(str(path.relative_to(root.resolve())), line_number, kind, redact_line(line)))
    return findings


def scan_workspace(root: Path) -> list[LeakFinding]:
    root = root.resolve()
    findings: list[LeakFinding] = []
    for path in iter_scannable_files(root):
        findings.extend(scan_file(path, root))
    return findings


def main() -> None:
    root = workspace_temp_base() / "demo-workspace"
    root.mkdir(parents=True, exist_ok=True)
    (root / "app.env").write_text("API_KEY='abc123456789xyz'\nDEBUG=true\n", encoding="utf-8")
    (root / ".git").mkdir(exist_ok=True)
    (root / ".git" / "ignored.env").write_text("TOKEN=shouldnotbesearched123\n", encoding="utf-8")
    for finding in scan_workspace(root):
        print(f"{finding.path}:{finding.line}:{finding.kind}:{finding.evidence}")


if __name__ == "__main__":
    main()
```

The output should show a redacted finding for `app.env`, while skipping `.git`.

## ⚠️ Common Mistakes

- Scanning a whole home directory instead of an approved project folder.
- Reporting the raw secret value in the finding.
- Reading giant files into memory without a size limit.
- Treating every regex match as confirmed compromise.
- Forgetting that `.git` history can contain old secrets even after a file is edited.

## 💡 Reminder

A leak detector should reduce exposure. If the report copies the raw secret, the scanner becomes part of the leak.

## 🧼 Clean-Code Lens

- Separate file discovery from pattern matching.
- Keep redaction as its own function and test it directly.
- Return structured findings rather than printing inside scanner logic.
- Prefer allowlists over broad "scan everything" behavior.
- Store relative paths in reports so absolute workstation paths are not leaked.

## 🧪 Practice Tasks

1. Add a pattern for `DATABASE_URL=` and make sure the report redacts the value.
2. Add a `max_findings` limit so a noisy file cannot flood the report.
3. Write a fixture with a `.png` suffix and confirm it is skipped.
4. Explain why `errors="replace"` may be safer for training scans than crashing on unusual bytes.
5. Create a small test that proves `.venv` files are skipped.

## ✅ Knowledge Check

1. Why should a beginner scanner require an approved workspace root?
2. What is the risk of printing the exact value that matched a secret pattern?
3. Why does extension allowlisting reduce accidental harm?
4. What is the difference between a likely leak and a confirmed incident?
5. Why should scanner reports use relative paths?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: authorization, scope, privacy, predictable behavior
END

QUESTION 2
BEGIN
  CONSIDER: secondary leak, logs, screenshots, issue trackers
END

QUESTION 3
BEGIN
  CONSIDER: binary files, performance, unrelated private data
END

QUESTION 4
BEGIN
  CONSIDER: regex evidence, owner review, revocation decision, context
END

QUESTION 5
BEGIN
  CONSIDER: workstation privacy, portability, least disclosure
END
```

## 🔗 Resources

- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `re`](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 `os`](https://docs.python.org/3.14/library/os.html)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

## 🧭 Takeaways

- Secret scanning must be scoped, bounded, and authorized.
- Reports should preserve evidence while removing raw values.
- Safe scanners skip irrelevant directories and oversized files.
- Deterministic fixtures make leak-prevention logic easier to trust.
