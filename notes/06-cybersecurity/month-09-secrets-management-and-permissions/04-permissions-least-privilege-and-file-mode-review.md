# 04 - Permissions, Least Privilege, and File Mode Review

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain least privilege for files, processes, users, and automation jobs.
- Read Unix-style file mode bits from metadata.
- Identify overly broad read/write/execute permissions in training fixtures.
- Describe Windows portability limits without guessing.
- Produce a safe permission-review summary.

## 🧠 Layman Explanation

Permissions answer a simple question: who can do what? A secret file should not be readable by everyone. A deployment token should not be able to delete every resource. A CI job that only runs tests should not have production admin rights.

Least privilege means giving the minimum access needed for the job, then reviewing when the job changes.

> Mental model: every extra permission is extra blast radius.

## 🌍 Why This Matters

Secret management fails when the secret value is hidden but the access around it is too broad. A file may contain no raw token, but if every process can read a credential cache, exposure is still likely. An automation script may store no password, but if its service account can create admin tokens, the risk is still high.

Python can help review metadata and produce clear handoff notes. It should not silently change permissions in beginner lessons. Review first, plan second, apply only with approval in real operations.

## 📚 Concept Walkthrough

| Permission Idea | Plain Meaning | Review Question |
|---|---|---|
| Owner read | File owner can read | Is the owner the process or person that needs it? |
| Group read | Group can read | Is the group intentionally scoped? |
| Other read | Everyone else can read | Is this unacceptable for secret-like files? |
| Write permission | File can be changed | Could another account alter a trusted config? |
| Execute permission | File can run or directory can be entered | Is execution needed for this path? |
| Service account scope | Automation identity access | Can it do more than the workflow requires? |

On Windows, the ACL model is different from Unix mode bits. Python can show mode-like metadata, but professional Windows permission review often needs platform-specific tools and policy context.

## 💻 Code Example

```python
from __future__ import annotations

import stat
from dataclasses import dataclass


@dataclass(frozen=True)
class FileModeReview:
    path: str
    mode: int
    purpose: str


def mode_string(mode: int) -> str:
    return stat.filemode(mode)


def review_mode(item: FileModeReview) -> list[str]:
    issues: list[str] = []
    if item.purpose == "secret" and mode_string(item.mode)[7] == "r":
        issues.append("secret-like file is readable by others")
    if item.purpose == "secret" and mode_string(item.mode)[8] == "w":
        issues.append("secret-like file is writable by others")
    if item.purpose == "config" and mode_string(item.mode)[8] == "w":
        issues.append("config file is writable by others")
    if item.path.endswith((".env", ".pem", ".key")) and mode_string(item.mode)[7] == "r":
        issues.append("sensitive extension has broad read permission")
    return issues or ["mode looks reviewable for this training fixture"]


def main() -> None:
    samples = [
        FileModeReview("settings.env", stat.S_IFREG | 0o600, "secret"),
        FileModeReview("public-example.env", stat.S_IFREG | 0o644, "secret"),
        FileModeReview("service.toml", stat.S_IFREG | 0o666, "config"),
    ]
    for sample in samples:
        print(sample.path, mode_string(sample.mode), review_mode(sample))


if __name__ == "__main__":
    main()
```

The example reviews fixture metadata. It does not call `chmod`, modify real files, or claim that one mode string tells the whole story on every operating system.

## ⚠️ Common Mistakes

- Assuming hiding a file name protects the file.
- Giving a CI job broad write access when it only needs read access.
- Making a secret file world-readable for convenience.
- Ignoring group membership when group permissions are broad.
- Pretending Unix mode bits fully explain Windows ACL behavior.

## 💡 Reminder

Review permissions before changing them. A rushed permission fix can break production or hide the real owner problem.

## 🧼 Clean-Code Lens

- Represent permission reviews as data first.
- Keep platform assumptions visible.
- Use fixture metadata for beginner exercises.
- Separate review reporting from mutation commands.
- Prefer "recommended owner review" over automatic permission changes.

## 🧪 Practice Tasks

1. Add a fixture for `deploy_key.pem` with mode `0o640` and decide whether group read needs owner review.
2. Add a rule that flags execute permission on `.env` files.
3. Write a short handoff note for a config file that is writable by others.
4. Explain why a CI token should be limited to the repository and environment it needs.
5. Create a table comparing file permissions, process permissions, and cloud IAM permissions.

## ✅ Knowledge Check

1. What does least privilege mean in plain language?
2. Why might a secret file with mode `0o644` be risky?
3. Why should beginner code avoid automatically changing permissions?
4. Why are Windows permissions not fully captured by Unix mode bits?
5. How can broad service-account permissions increase blast radius?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: minimum access, intended task, review when needs change
END

QUESTION 2
BEGIN
  CONSIDER: other read, shared systems, copied reports
END

QUESTION 3
BEGIN
  CONSIDER: production breakage, ownership, approval, audit trail
END

QUESTION 4
BEGIN
  CONSIDER: ACLs, platform-specific policy, mode approximation
END

QUESTION 5
BEGIN
  CONSIDER: lateral access, destructive scope, credential misuse
END
```

## 🔗 Resources

- [Python 3.14 `stat`](https://docs.python.org/3.14/library/stat.html)
- [Python 3.14 `os`](https://docs.python.org/3.14/library/os.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [OWASP Least Privilege Principle](https://owasp.org/www-community/controls/Least_Privilege_Principle)

## 🧭 Takeaways

- Least privilege applies to files, processes, people, tokens, and automation.
- Permission review should be cautious, documented, and platform-aware.
- Metadata-based checks are useful, but they do not replace owner judgment.
- Beginner tools should report and recommend, not silently mutate.
