# Secrets, Permissions, Caches, And Artifacts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain four CI safety topics: secrets, permissions, caches, and artifacts.
- Redact sensitive-looking values from shared output.
- Describe least privilege for beginner workflows.
- Decide what should and should not become a CI artifact.

## 🧠 Layman Explanation

CI runners are temporary helpers, but they can still see important information. A workflow might receive a token, download dependencies into a cache, or upload a report artifact. Each feature is useful, and each feature can leak or preserve the wrong thing if used carelessly.

Treat CI output like a project notice board. Post what teammates need. Do not post private keys, customer data, personal folders, or large piles of clutter.

> Key mental model: CI safety is about what the runner can read, write, remember, and publish.

## 🌍 Why This Matters

Professional CI pipelines often handle repository tokens, package credentials, reports, coverage files, screenshots, build archives, and deployment metadata. A beginner does not need to master every security detail immediately, but they do need good defaults:

- Use the narrowest token permissions that still work.
- Do not print secrets.
- Cache dependency downloads, not private project output.
- Upload only artifacts that reviewers genuinely need.

## 📚 Concept Walkthrough

| Topic | Plain Meaning | Safe Beginner Habit |
|---|---|---|
| Secret | Sensitive value stored outside code | Reference it only when needed and never print it |
| Permission | What the workflow token may do | Start with `contents: read` for test-only workflows |
| Cache | Reused downloaded data | Cache dependencies using lock files or requirement files |
| Artifact | File uploaded after a run | Upload reports, not private raw data |

Security also affects workflow text. Values from issue titles, pull-request bodies, branch names, and other user-controlled contexts should not be placed directly into shell commands.

## 💻 Code Example

This example redacts sensitive-looking strings and validates artifact paths as project-relative report files.

```python
from __future__ import annotations

from pathlib import PurePosixPath


SENSITIVE_WORDS = ("token", "secret", "password", "api_key")


def redact_log_line(line: str) -> str:
    lowered = line.lower()
    if any(word in lowered for word in SENSITIVE_WORDS):
        return "[REDACTED CI LOG LINE]"
    return line


def artifact_path_is_safe(path_text: str) -> bool:
    path = PurePosixPath(path_text)
    if path.is_absolute() or ".." in path.parts:
        return False
    if path.suffix not in {".txt", ".xml", ".json", ".html"}:
        return False
    return path.parts[0] in {"reports", "coverage", "test-results"}


sample_lines = ["tests passed", "API_TOKEN=abc123 should not be shown"]
print([redact_log_line(line) for line in sample_lines])
print(artifact_path_is_safe("reports/pytest-summary.txt"))
print(artifact_path_is_safe("../private/customer-data.csv"))
```

This is a teaching filter, not a complete security product. Real teams should prevent secrets from reaching logs in the first place.

## ⚠️ Common Mistakes

- Printing all environment variables while debugging.
- Giving write permissions to a workflow that only reads code and runs tests.
- Uploading raw test fixtures that contain private data.
- Caching generated files that should be rebuilt.
- Using untrusted pull-request text directly inside shell commands.

## 💡 Reminder

The safest secret is the one your test workflow does not need.

## 🧼 Clean-Code Lens

- Make permissions explicit.
- Keep secrets out of demo workflows unless the lesson is specifically about secret handling.
- Use fictional fixture data.
- Upload stable reports with project-relative paths.
- Review logs as if they were visible to a future teammate.

## 🧪 Practice Tasks

1. Add `reports/coverage.xml` as a safe artifact path.
2. Add a rejected path with an absolute Windows-style drive prefix.
3. Write a safe public log line for a failed test.
4. Explain why a test-only workflow usually does not need write permission.
5. List one file that should not be uploaded as a CI artifact.

## ✅ Knowledge Check

1. What is a CI secret?
2. Why should permissions start narrow?
3. What is the difference between a cache and an artifact?
4. Why is printing environment variables risky?
5. Why are user-controlled workflow contexts security-sensitive?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: sensitive value, token, credential, outside code
END

CHECK 2
BEGIN
  KEYWORDS: least privilege, reduce damage, test-only workflow
END

CHECK 3
BEGIN
  KEYWORDS: reuse dependency data, upload review report
END

CHECK 4
BEGIN
  KEYWORDS: secrets, paths, private config, logs persist
END

CHECK 5
BEGIN
  KEYWORDS: script injection, branch names, titles, untrusted input
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib Pure paths](https://docs.python.org/3.14/library/pathlib.html#pure-paths)
- [GitHub Actions documentation: using secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets)
- [GitHub Actions documentation: GITHUB_TOKEN](https://docs.github.com/en/actions/concepts/security/github_token)
- [GitHub Actions documentation: script injections](https://docs.github.com/en/actions/concepts/security/script-injections)
- [GitHub Actions documentation: dependency caching](https://docs.github.com/en/actions/concepts/workflows-and-actions/dependency-caching)

## 🧭 Takeaways

- CI can read, write, cache, and publish more than beginners expect.
- Test workflows should start with narrow permissions.
- Logs and artifacts need privacy review.
- Avoid feeding untrusted context directly into shell commands.
