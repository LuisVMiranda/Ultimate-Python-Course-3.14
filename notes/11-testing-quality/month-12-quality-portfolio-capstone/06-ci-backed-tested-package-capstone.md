# CI-Backed Tested Package Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local quality portfolio planner for a tested package.
- Validate package evidence, workflow text, and public review notes.
- Draft a CI workflow that mirrors local checks.
- Run the capstone in demo mode or explicit test mode.

## 🧠 Layman Explanation

This capstone is a portfolio assembly desk. You will describe a small tested package, check whether the evidence is complete, produce a safe workflow draft, and generate a review note.

The script does not publish anything. It helps you practice the decisions that make a tested package credible.

> Key mental model: a professional portfolio package shows code, checks, CI plan, and honest review evidence together.

## 🌍 Why This Matters

By this point in the Testing and Quality realm, you have practiced assertions, `unittest`, pytest concepts, fixtures, mocks, files, coverage, debugging, linting, CI, property thinking, and test strategy. The final month ties those skills into a visible package story.

This capstone stays safe:

- No network calls.
- No package publishing.
- No real secrets.
- No real customer data.
- No shell execution from the lesson code.
- No real user-folder scanning.

## 📚 Concept Walkthrough

| Capstone Piece | Responsibility | Professional Habit |
|---|---|---|
| `PackageEvidence` | Describes files, commands, and risks | Make quality claims explicit |
| `validate_evidence()` | Rejects missing or unsafe evidence | Check before publishing |
| `build_workflow()` | Drafts a CI workflow | Mirror local commands |
| `build_review_note()` | Summarizes evidence and limits | Avoid overclaiming |
| `--test` mode | Runs deterministic checks | Keep demo and tests separate |

## 💻 Complete Capstone

Save this as `quality_portfolio_capstone.py`. Run the demo with `python quality_portfolio_capstone.py`. Run tests with `python quality_portfolio_capstone.py --test`.

```python
from __future__ import annotations

import argparse
from dataclasses import dataclass


REQUIRED_PATHS = {
    "pyproject.toml",
    "README.md",
    "src/support_tools/__init__.py",
    "src/support_tools/receipts.py",
    "tests/test_receipts.py",
    ".github/workflows/quality.yml",
}
SENSITIVE_WORDS = ("token", "password", "secret", "api_key", "c:\\", "/home/")


@dataclass(frozen=True)
class PackageEvidence:
    package_name: str
    python_version: str
    paths: tuple[str, ...]
    local_commands: tuple[tuple[str, ...], ...]
    tests_describe: tuple[str, ...]
    limitations: tuple[str, ...]


def normalize_path(path: str) -> str:
    return path.strip().replace("\\", "/")


def is_public_safe(text: str) -> bool:
    lowered = text.lower()
    return not any(word in lowered for word in SENSITIVE_WORDS)


def validate_package_name(package_name: str) -> str:
    cleaned = package_name.strip().replace("-", "_")
    if not cleaned.isidentifier():
        raise ValueError("package name must be a valid Python identifier")
    return cleaned


def missing_paths(evidence: PackageEvidence) -> list[str]:
    present = {
        normalize_path(path)
        for path in evidence.paths
        if normalize_path(path) and not normalize_path(path).startswith(("/", "../"))
    }
    return sorted(REQUIRED_PATHS - present)


def validate_evidence(evidence: PackageEvidence) -> None:
    validate_package_name(evidence.package_name)
    if evidence.python_version != "3.14":
        raise ValueError("portfolio evidence must target Python 3.14")
    missing = missing_paths(evidence)
    if missing:
        raise ValueError("missing required files: " + ", ".join(missing))
    if not evidence.local_commands:
        raise ValueError("at least one local command is required")
    if len(evidence.tests_describe) < 2:
        raise ValueError("tests must describe at least two behaviors")
    if not evidence.limitations:
        raise ValueError("at least one limitation is required")

    public_text = " ".join(
        [
            evidence.package_name,
            evidence.python_version,
            " ".join(evidence.paths),
            " ".join(" ".join(command) for command in evidence.local_commands),
            " ".join(evidence.tests_describe),
            " ".join(evidence.limitations),
        ]
    )
    if not is_public_safe(public_text):
        raise ValueError("evidence contains private or sensitive text")


def build_workflow(evidence: PackageEvidence) -> str:
    package_name = validate_package_name(evidence.package_name)
    validate_evidence(evidence)
    command_lines = [" ".join(command) for command in evidence.local_commands]
    run_steps = "\n".join(f"      - run: {command}" for command in command_lines)
    return (
        "name: quality\n\n"
        "on:\n"
        "  push:\n"
        "  pull_request:\n\n"
        "permissions:\n"
        "  contents: read\n\n"
        "jobs:\n"
        "  tests:\n"
        "    runs-on: ubuntu-latest\n"
        "    steps:\n"
        "      - uses: actions/checkout@v6\n"
        "      - uses: actions/setup-python@v6\n"
        "        with:\n"
        f"          python-version: \"{evidence.python_version}\"\n"
        "          cache: \"pip\"\n"
        f"      - run: python -m pip install -e \".[test]\"  # installs {package_name}\n"
        f"{run_steps}\n"
    )


def build_review_note(evidence: PackageEvidence) -> str:
    validate_evidence(evidence)
    lines = [
        "Quality Portfolio Review",
        "========================",
        f"Package: {validate_package_name(evidence.package_name)}",
        f"Python: {evidence.python_version}",
        "Local commands:",
    ]
    for command in evidence.local_commands:
        lines.append(f"- {' '.join(command)}")
    lines.append("Tests describe:")
    for behavior in evidence.tests_describe:
        lines.append(f"- {behavior}")
    lines.append("Known limits:")
    for limitation in evidence.limitations:
        lines.append(f"- {limitation}")
    lines.append("Conclusion: evidence supports confidence but still needs human review.")
    return "\n".join(lines)


def sample_evidence() -> PackageEvidence:
    return PackageEvidence(
        package_name="support_tools",
        python_version="3.14",
        paths=tuple(sorted(REQUIRED_PATHS)),
        local_commands=(
            ("python", "-m", "compileall", "src/support_tools"),
            ("python", "-m", "pytest", "tests"),
        ),
        tests_describe=(
            "receipt totals reject invalid quantities",
            "receipt formatting uses fictional public data",
            "quality gate commands are documented",
        ),
        limitations=(
            "workflow is a draft until run on a real repository",
            "passing checks do not replace code review",
        ),
    )


def run_demo() -> int:
    evidence = sample_evidence()
    print(build_review_note(evidence))
    print()
    print(build_workflow(evidence))
    return 0


def test_sample_evidence_is_valid() -> None:
    validate_evidence(sample_evidence())


def test_missing_required_path_is_rejected() -> None:
    evidence = sample_evidence()
    reduced_paths = tuple(path for path in evidence.paths if path != "README.md")
    broken = PackageEvidence(
        evidence.package_name,
        evidence.python_version,
        reduced_paths,
        evidence.local_commands,
        evidence.tests_describe,
        evidence.limitations,
    )

    try:
        validate_evidence(broken)
    except ValueError as error:
        assert "README.md" in str(error)
    else:
        raise AssertionError("missing README should be rejected")


def test_sensitive_text_is_rejected() -> None:
    evidence = sample_evidence()
    unsafe = PackageEvidence(
        evidence.package_name,
        evidence.python_version,
        evidence.paths,
        evidence.local_commands,
        ("prints token for debugging", "receipt totals reject invalid quantities"),
        evidence.limitations,
    )

    try:
        validate_evidence(unsafe)
    except ValueError as error:
        assert "sensitive" in str(error)
    else:
        raise AssertionError("sensitive evidence should be rejected")


def test_workflow_uses_least_privilege_permissions() -> None:
    workflow = build_workflow(sample_evidence())

    assert "permissions:\n  contents: read" in workflow
    assert "python-version: \"3.14\"" in workflow
    assert "python -m pytest tests" in workflow


def test_review_note_names_limits() -> None:
    note = build_review_note(sample_evidence())

    assert "Known limits:" in note
    assert "human review" in note
    assert "token" not in note.lower()
    assert "C:\\" not in note
    assert "/home/" not in note


def test_invalid_package_name_is_rejected() -> None:
    evidence = sample_evidence()
    broken = PackageEvidence(
        "../support_tools",
        evidence.python_version,
        evidence.paths,
        evidence.local_commands,
        evidence.tests_describe,
        evidence.limitations,
    )

    try:
        validate_evidence(broken)
    except ValueError as error:
        assert str(error) == "package name must be a valid Python identifier"
    else:
        raise AssertionError("invalid package name should be rejected")


def run_tests() -> int:
    import pytest

    return pytest.main([__file__])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Quality portfolio capstone")
    parser.add_argument("--test", action="store_true", help="run capstone tests")
    args = parser.parse_args(argv)
    if args.test:
        return run_tests()
    return run_demo()


if __name__ == "__main__":
    raise SystemExit(main())
```

## ⚠️ Common Mistakes

- Treating a workflow draft as proof before it has run.
- Publishing package evidence that includes secrets or private local paths.
- Claiming support for Python versions outside the tested range.
- Forgetting to document what tests actually describe.
- Leaving limitations out of the portfolio because they feel less impressive.

## 💡 Reminder

A strong capstone is honest about what passed, what was checked, and what still needs review.

## 🧼 Clean-Code Lens

- Keep validation separate from formatting.
- Use `tuple[str, ...]` for immutable evidence lists.
- Build workflow text from already validated data.
- Keep demo mode and test mode separate.
- Avoid shell execution in teaching code unless that is the explicit lesson.

## 🧪 Practice Tasks

1. Add `LICENSE` to `REQUIRED_PATHS` and update the sample evidence.
2. Add a local command for `python -m pytest --maxfail=1 tests`.
3. Add a limitation explaining manual accessibility or usability review.
4. Add a check that rejects workflow text containing broad `contents: write`.
5. Write a README paragraph that tells a reviewer how to run the capstone.

## ✅ Knowledge Check

1. Why does the capstone validate evidence before building workflow text?
2. Why does it require at least one limitation?
3. Why is `permissions: contents: read` included in the workflow draft?
4. Why does demo mode avoid running tests automatically?
5. What does this capstone prove, and what does it not prove?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: safe inputs, no private text, trusted workflow draft
END

CHECK 2
BEGIN
  KEYWORDS: honest scope, reviewer trust, no overclaim
END

CHECK 3
BEGIN
  KEYWORDS: least privilege, token scope, reduce damage
END

CHECK 4
BEGIN
  KEYWORDS: beginner-friendly, explicit --test, predictable demo
END

CHECK 5
BEGIN
  KEYWORDS: package evidence, local checks, CI draft, not production proof
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: compileall](https://docs.python.org/3.14/library/compileall.html)
- [Official pytest documentation: how to invoke pytest](https://docs.pytest.org/en/stable/how-to/usage.html)
- [Python Packaging User Guide: writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)
- [GitHub Docs: building and testing Python](https://docs.github.com/en/actions/how-tos/writing-workflows/building-and-testing/building-and-testing-python)
- [GitHub Docs: script injections](https://docs.github.com/en/actions/concepts/security/script-injections)

## 🧭 Takeaways

- The final quality capstone combines package structure, tests, local checks, CI, and review notes.
- Validation protects portfolio evidence before it becomes public.
- CI workflow drafts should mirror local commands and use least privilege.
- Passing checks support confidence, but human review still matters.
