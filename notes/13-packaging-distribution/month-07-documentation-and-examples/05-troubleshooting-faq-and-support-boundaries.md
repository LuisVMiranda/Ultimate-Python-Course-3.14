# Troubleshooting, FAQ, And Support Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Write troubleshooting guidance that helps users report useful evidence.
- Explain why support instructions must protect private data.
- Design FAQ entries around common package setup failures.
- Scan support text for risky disclosure patterns.

## 🧠 Layman Explanation

Troubleshooting is a map for when the happy path fails. It should tell users what to check, what evidence to collect, and what not to share.

> Key mental model: support documentation should make failure safer and easier to describe.

A good support section does not promise unlimited help. It sets boundaries: supported Python versions, supported input formats, what logs are useful, and what data should be redacted.

## 🌍 Why This Matters

Professional packages need support habits. Users may report installation errors, CLI argument mistakes, missing files, or output differences. If the README asks for useful details, maintainers can respond faster. If it asks for too much, users may paste secrets, customer data, local paths, or access tokens into public issues.

Support boundaries are also a maintainability tool. They prevent a small package from becoming responsible for every environment, operating system, package manager, or private workflow.

## 📚 Concept Walkthrough

| Support Area | Good Guidance | Risky Guidance |
|---|---|---|
| Error reports | Include command, Python version, expected result, actual result | Paste entire environment dump |
| Sample data | Use fictional minimal input | Upload real customer files |
| Logs | Include short redacted tracebacks | Paste tokens or internal URLs |
| Scope | State supported formats and versions | Promise every workflow works |

## 💻 Code Example

This scanner checks support text for useful evidence requests and unsafe disclosure requests.

```python
from pathlib import Path
import json


USEFUL_SUPPORT_PHRASES = (
    "python version",
    "command",
    "expected result",
    "actual result",
    "minimal sample",
)
UNSAFE_SUPPORT_PHRASES = (
    "paste your token",
    "upload real customer data",
    "share your .env",
    "send your password",
)


def create_support_readme(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "# Ledger Tools\n\n"
        "## Troubleshooting\n\n"
        "- Confirm your Python version is 3.14 or later.\n"
        "- Run the command again with a minimal sample CSV.\n"
        "- Compare the expected result with the actual result.\n\n"
        "## Support\n\n"
        "When opening an issue, include the command, Python version, expected result, "
        "actual result, and a minimal sample that contains no real customer data.\n",
        encoding="utf-8",
    )


def review_support_text(readme_path: Path) -> dict[str, object]:
    text = readme_path.read_text(encoding="utf-8").lower()
    present_useful = [phrase for phrase in USEFUL_SUPPORT_PHRASES if phrase in text]
    present_unsafe = [phrase for phrase in UNSAFE_SUPPORT_PHRASES if phrase in text]
    return {
        "useful_evidence_count": len(present_useful),
        "missing_evidence_phrases": sorted(set(USEFUL_SUPPORT_PHRASES) - set(present_useful)),
        "unsafe_phrases": present_unsafe,
        "ready_for_support_review": len(present_useful) >= 4 and not present_unsafe,
    }


def main() -> None:
    readme_path = Path("generated/month07-support-boundaries/README.md")
    create_support_readme(readme_path)
    print(json.dumps(review_support_text(readme_path), indent=2))


if __name__ == "__main__":
    main()
```

This kind of scanner is a guardrail. A human still needs to read the support text for tone, clarity, and accuracy.

## ⚠️ Common Mistakes

- Asking users to paste full logs without redaction guidance.
- Forgetting to say which Python versions are supported.
- Treating all installation problems as package bugs.
- Telling users to share real data so a maintainer can reproduce a bug.
- Writing FAQ entries that describe old behavior after a release changes.

## 💡 Reminder

Good support docs collect enough evidence to debug while refusing secrets and real private data.

## 🧼 Clean-Code Lens

- Keep phrase lists explicit and easy to review.
- Use lowercase comparisons for simple text scans.
- Return missing evidence phrases so writers know what to improve.
- Keep support examples fictional and local-only.
- Treat privacy guidance as part of documentation quality.

## 🧪 Practice Tasks

1. Add a required phrase for `traceback`.
2. Add an unsafe phrase for `private key`.
3. Write a FAQ entry for "command not found" after installation.
4. Write a redaction sentence that tells users not to paste secrets.

## ✅ Knowledge Check

1. Why should support docs ask for Python version?
2. Why are minimal samples better than real customer files?
3. What is the difference between troubleshooting and support?
4. Why should public issue instructions mention redaction?
5. What does the scanner not replace?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: compatibility, reproducibility, packaging environment
END

QUESTION 2
BEGIN
  CONSIDER: privacy, small reproduction, safe sharing
END

QUESTION 3
BEGIN
  CONSIDER: self-check steps, maintainer help, evidence collection
END

QUESTION 4
BEGIN
  CONSIDER: secrets, tokens, customer data, public issue history
END

QUESTION 5
BEGIN
  CONSIDER: human review, tone, accuracy, release-specific behavior
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: sys](https://docs.python.org/3.14/library/sys.html)
- [Official Python 3.14 documentation: traceback](https://docs.python.org/3.14/library/traceback.html)
- [Python Packaging User Guide: Packaging Python projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Keep a Changelog: Guiding principles](https://keepachangelog.com/en/1.1.0/)

## 🧭 Takeaways

- Troubleshooting should help users recover from common failures.
- Support instructions should request useful evidence without inviting private data leaks.
- FAQ and support sections need release-by-release maintenance.

