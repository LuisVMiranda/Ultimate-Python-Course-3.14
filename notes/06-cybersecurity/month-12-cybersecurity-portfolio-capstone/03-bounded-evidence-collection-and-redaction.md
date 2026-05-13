# 03 - Bounded Evidence Collection and Redaction

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Collect evidence from approved local files only.
- Compute file hashes for traceability.
- Apply suffix and size limits before reading content.
- Redact secret-like and personal-data-like text.
- Explain the performance and privacy reasons for bounded collection.

## 🧠 Layman Explanation

Evidence collection is like taking notes during an inspection. You write down enough to support your conclusion, but you do not copy private material into every report.

The tool should collect facts, not secrets.

> Mental model: evidence should be traceable, minimal, and safe to share.

## 🌍 Why This Matters

Security reports often handle sensitive context: file names, logs, emails, tokens, hostnames, and incident notes. Even in a training project, learners should practice redaction and collection limits.

This lesson keeps the collector local and deterministic. It does not scan networks or inspect real systems.

## 📚 Concept Walkthrough

| Control | Purpose | Example |
|---|---|---|
| Approved root | Prevent path escape | Only read inside `fixtures/` |
| Suffix allowlist | Avoid unexpected file types | Read `.txt`, `.log`, `.json` |
| Size limit | Prevent huge reads | Skip files above a threshold |
| Hashing | Identify evidence without copying it | Store SHA-256 digest |
| Redaction | Reduce privacy exposure | Replace emails and tokens |

## 💻 Code Example

```python
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path


SECRET_RE = re.compile(r"(?i)(token|password|api[_-]?key)\s*[:=]\s*([^\s,;]+)")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


@dataclass(frozen=True)
class EvidenceRecord:
    relative_path: str
    size_bytes: int
    sha256: str
    preview: str
    flags: tuple[str, ...]


def ensure_inside(root: Path, candidate: Path) -> Path:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    if resolved_candidate != resolved_root and resolved_root not in resolved_candidate.parents:
        raise ValueError("candidate path escaped approved root")
    return resolved_candidate


def redact_text(text: str) -> str:
    text = SECRET_RE.sub(lambda match: f"{match.group(1)}=[REDACTED]", text)
    return EMAIL_RE.sub("[EMAIL]", text)


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def collect_evidence(source_root: Path, allowed_suffixes: tuple[str, ...], max_file_bytes: int) -> list[EvidenceRecord]:
    root = source_root.resolve()
    records: list[EvidenceRecord] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        safe_path = ensure_inside(root, path)
        flags: list[str] = []
        if safe_path.suffix.lower() not in allowed_suffixes:
            continue
        size = safe_path.stat().st_size
        if size > max_file_bytes:
            records.append(EvidenceRecord(str(safe_path.relative_to(root)), size, "", "", ("skipped-too-large",)))
            continue
        text = safe_path.read_text(encoding="utf-8", errors="replace")
        if SECRET_RE.search(text):
            flags.append("secret-like-text")
        if EMAIL_RE.search(text):
            flags.append("email-like-text")
        records.append(
            EvidenceRecord(
                relative_path=str(safe_path.relative_to(root)),
                size_bytes=size,
                sha256=file_sha256(safe_path),
                preview=redact_text(text[:160]),
                flags=tuple(flags),
            )
        )
    return records


if __name__ == "__main__":
    fixture_root = Path.cwd() / ".verification-temp" / "month12-evidence-demo" / "fixtures"
    fixture_root.mkdir(parents=True, exist_ok=True)
    (fixture_root / "sample.log").write_text("user=maya@example.test token=abc123 status=failed", encoding="utf-8")
    for record in collect_evidence(fixture_root, (".log", ".txt", ".json"), 20_000):
        print(record)
```

This collector records hashes and redacted previews. It does not preserve raw sensitive content in the report object.

## ⚠️ Common Mistakes

- Reading every file type because it is easy.
- Loading very large files into memory without a limit.
- Copying raw token values into findings.
- Treating hashes as encryption.
- Allowing relative paths like `..` to escape the approved root.

## 💡 Reminder

Collect the smallest useful evidence set that supports the review.

## 🧼 Clean-Code Lens

- Keep redaction in one function.
- Keep hashing separate from text parsing.
- Use streaming reads for hashes.
- Skip unknown suffixes by default.
- Store relative paths in reports.

## 🧪 Practice Tasks

1. Add a `private-ip-like-text` flag.
2. Add support for `.csv` files.
3. Change the preview length to a named constant.
4. Add a test fixture that should be skipped because it is too large.
5. Explain why the report stores relative paths.

## ✅ Knowledge Check

1. Why does the collector check suffixes before reading content?
2. What does SHA-256 prove in this lesson?
3. Why is redaction applied to previews?
4. How does `max_file_bytes` help performance?
5. Why should evidence collection stay local in this capstone?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: expected file types, safety, less surprise
END

QUESTION 2
BEGIN
  CONSIDER: integrity fingerprint, not secrecy, traceability
END

QUESTION 3
BEGIN
  CONSIDER: privacy, safe reports, token and email patterns
END

QUESTION 4
BEGIN
  CONSIDER: bounded reads, memory, predictable runtime
END

QUESTION 5
BEGIN
  CONSIDER: authorization, deterministic fixtures, no live systems
END
```

## 🔗 Resources

- [Python 3.14 `hashlib`](https://docs.python.org/3.14/library/hashlib.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `re`](https://docs.python.org/3.14/library/re.html)
- [OWASP Secure Coding Practices Quick Reference Guide](https://owasp.org/www-project-secure-coding-practices-quick-reference-guide/)

## 🧭 Takeaways

- Evidence collection needs boundaries.
- Hashes support integrity, not confidentiality.
- Redacted previews are safer than raw excerpts.
- Size and suffix limits protect reliability.

