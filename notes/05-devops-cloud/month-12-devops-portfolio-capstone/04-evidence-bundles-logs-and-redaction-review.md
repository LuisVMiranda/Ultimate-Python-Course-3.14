# Evidence Bundles, Logs, and Redaction Review

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Redact sensitive values from log-like text.
- Create a small evidence manifest.
- Package approved generated files into a ZIP archive.
- Explain why evidence bundles need strict inclusion rules.

## 🧠 Layman Explanation

An evidence bundle is a folder or archive that says, "Here is what happened during this run." It is useful during reviews, incidents, and portfolio demos because it gives proof instead of vague claims.

But evidence can also leak secrets. Before packaging anything, the toolkit must decide what is allowed inside and must redact risky text.

> Key mental model: bundle only what you would be comfortable handing to another engineer for review.

## 🌍 Why This Matters

Operational evidence often contains paths, hostnames, tokens, account IDs, and error messages. A professional tool never blindly zips an entire workspace. It creates a known set of outputs, redacts sensitive patterns, and writes a manifest so reviewers can see what was included.

For a portfolio project, this teaches a valuable habit: proof should be useful and privacy-aware at the same time.

## 📚 Concept Walkthrough

| Bundle Piece | Purpose | Safety Rule |
|---|---|---|
| Markdown report | Human-readable summary | No raw secrets |
| JSON report | Machine-readable findings | Stable schema |
| Sanitized log | Review context | Redacted before packaging |
| Manifest | File list and hashes | Includes only approved names |
| ZIP archive | Portable artifact | Built from generated output only |

## 💻 Code Example

```python
from __future__ import annotations

import hashlib
import json
import re
import zipfile
from pathlib import Path


APPROVED_BUNDLE_FILES = {
    "cloud-ops-report.md",
    "cloud-ops-report.json",
    "sanitized-run.log",
    "manifest.json",
}

SECRET_PATTERNS = [
    re.compile(r"(?i)((?:token|secret|password|api_key)=)([^\s]+)"),
    re.compile(r"(?i)(authorization:\s*bearer\s+)([^\s]+)"),
]


def redact_text(text: str) -> str:
    redacted = text
    for pattern in SECRET_PATTERNS:
        redacted = pattern.sub(lambda match: f"{match.group(1)}<redacted>", redacted)
    return redacted


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(64 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_manifest(output_dir: Path) -> Path:
    entries: list[dict[str, str]] = []
    for path in sorted(output_dir.iterdir()):
        if path.name == "manifest.json":
            continue
        if path.name in APPROVED_BUNDLE_FILES and path.is_file():
            entries.append({"name": path.name, "sha256": sha256_file(path)})
    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(json.dumps({"files": entries}, indent=2), encoding="utf-8")
    return manifest_path


def create_bundle(output_dir: Path, bundle_path: Path) -> Path:
    manifest_path = write_manifest(output_dir)
    approved_paths = [
        output_dir / name
        for name in sorted(APPROVED_BUNDLE_FILES)
        if (output_dir / name).exists()
    ]
    if manifest_path not in approved_paths:
        approved_paths.append(manifest_path)

    with zipfile.ZipFile(bundle_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in approved_paths:
            if path.parent.resolve() != output_dir.resolve():
                raise ValueError("bundle file must come from the output directory")
            archive.write(path, arcname=path.name)
    return bundle_path


if __name__ == "__main__":
    output = Path(".verification-temp/month12-lesson04-output")
    output.mkdir(parents=True, exist_ok=True)
    raw_log = "deploy token=abc123 Authorization: Bearer secret-value status=ok"
    (output / "sanitized-run.log").write_text(redact_text(raw_log), encoding="utf-8")
    (output / "cloud-ops-report.md").write_text("# Cloud Ops Report\n", encoding="utf-8")
    (output / "cloud-ops-report.json").write_text("[]\n", encoding="utf-8")
    bundle = create_bundle(output, output / "cloud-ops-evidence.zip")
    print(bundle)
```

The bundle includes only approved generated files. It does not zip source code, fixture inputs, hidden folders, or the whole project.

## ⚠️ Common Mistakes

- Zipping the entire repository because it is convenient.
- Redacting after packaging instead of before packaging.
- Forgetting that logs can contain authorization headers.
- Including fixture inputs that were supposed to stay private.
- Creating a ZIP without a manifest, leaving reviewers unsure what changed.

## 💡 Reminder

An evidence bundle should be intentionally assembled, not swept up from a directory.

## 🧼 Clean-Code Lens

- Keep approved bundle filenames explicit.
- Redact text before writing packageable files.
- Hash files in chunks so large files do not need to load fully into memory.
- Use archive names that do not include private local paths.
- Keep bundle creation deterministic.

## 🧪 Practice Tasks

1. Add redaction for `client_secret: value` lines.
2. Add file sizes to the manifest.
3. Reject bundle paths that are inside the input fixture directory.
4. Add a `created_by` field to the manifest.
5. Write a test that proves the raw token is not inside `sanitized-run.log`.

## ✅ Knowledge Check

1. Why should the bundle use an approved filename list?
2. What does the manifest prove?
3. Why should redaction happen before packaging?
4. Why does `arcname=path.name` matter?
5. Why does `sha256_file()` read in chunks?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: inclusion allowlist, hashes, privacy, archive paths, memory use
  WATCH: do not package raw logs or full workspaces
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: zipfile](https://docs.python.org/3.14/library/zipfile.html)
- [Official Python 3.14 documentation: hashlib](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python 3.14 documentation: re](https://docs.python.org/3.14/library/re.html)
- [OWASP Cheat Sheet Series: Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## 🧭 Takeaways

- Evidence is useful only when it is safe to share with the intended reviewer.
- Redaction and inclusion rules protect both users and operators.
- A manifest makes generated artifacts easier to audit.
