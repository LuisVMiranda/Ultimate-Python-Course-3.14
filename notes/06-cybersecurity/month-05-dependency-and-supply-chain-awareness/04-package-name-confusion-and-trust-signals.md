# 04 - Package Name Confusion and Trust Signals

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain typosquatting, dependency confusion, and brandjacking in safe defensive terms.
- Normalize Python package names before comparing them.
- Build a small similarity heuristic for approved package names.
- Identify trust signals that need human review.
- Avoid publishing sensitive internal package names in reports.

## 🧠 Layman Explanation

Name-confusion attacks work like a fake storefront with a name that looks almost right. A rushed developer may type the wrong package name, or a tool may fetch a public package when the team meant an internal one.

The defender's first job is not to accuse the package. It is to notice "this name is close enough to a trusted name that someone should double-check it."

> Mental model: name similarity is a smoke alarm, not a court verdict.

## 🌍 Why This Matters

OWASP describes dependency chain abuse patterns such as dependency confusion, dependency hijacking, typosquatting, and brandjacking. Python teams should understand these ideas because package installation can happen on developer machines, CI servers, and release builders.

This lesson uses local approved-name fixtures. It does not search public indexes, test malicious packages, or reveal real internal names.

## 📚 Concept Walkthrough

| Risk Pattern | Plain Meaning | Defensive Review Step |
|---|---|---|
| Typosquatting | Similar misspelled public name | Compare against approved names |
| Dependency confusion | Public package shadows internal name | Confirm index and namespace policy |
| Brandjacking | Name imitates a trusted organization | Verify ownership and source |
| Hijacking | Trusted package account or release changes | Review provenance, signatures, and release notes |
| Abandoned package | Maintainers no longer active | Decide whether continued use is acceptable |

Many trust signals require external systems and organizational policy. A beginner reporter can still produce useful local evidence: normalized names, similarity labels, direct references, and missing index notes.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher


APPROVED_NAMES = {"requests", "httpx", "fastapi", "company-data-client"}


@dataclass(frozen=True)
class NameReview:
    package: str
    normalized: str
    label: str
    evidence: str
    next_step: str


def normalize_package_name(name: str) -> str:
    normalized = name.strip().lower().replace("_", "-").replace(".", "-")
    while "--" in normalized:
        normalized = normalized.replace("--", "-")
    return normalized


def closest_approved_name(name: str, approved: set[str]) -> tuple[str, float]:
    normalized = normalize_package_name(name)
    best_name = ""
    best_score = 0.0
    for candidate in approved:
        score = SequenceMatcher(None, normalized, normalize_package_name(candidate)).ratio()
        if score > best_score:
            best_name = candidate
            best_score = score
    return best_name, best_score


def review_package_name(name: str, approved: set[str] = APPROVED_NAMES) -> NameReview:
    normalized = normalize_package_name(name)
    normalized_approved = {normalize_package_name(item) for item in approved}
    closest, score = closest_approved_name(name, approved)

    if normalized in normalized_approved:
        return NameReview(name, normalized, "approved_name_match", "name matches approved list", "Confirm version and source policy.")

    if score >= 0.82:
        return NameReview(
            name,
            normalized,
            "similar_name_review",
            f"name is {score:.0%} similar to approved name '{closest}'",
            "Confirm this is not a typo or namespace confusion.",
        )

    if normalized.startswith("company-"):
        return NameReview(
            name,
            normalized,
            "internal_namespace_review",
            "name appears to use an internal-style prefix",
            "Confirm index routing and avoid exposing private package names.",
        )

    return NameReview(name, normalized, "new_name_review", "name is not in approved fixture list", "Review source, owner, purpose, and version policy.")


for package in ["requests", "request", "company_data_client", "company-payroll-client", "yaml"]:
    print(review_package_name(package))
```

The similarity threshold is a training heuristic. Real teams combine automated checks, package-index policy, code review, and private registry controls.

## ⚠️ Common Mistakes

- Treating name similarity as proof of an attack.
- Reporting real internal package names in public tickets.
- Comparing raw names without normalization.
- Ignoring package source because the name looks familiar.
- Trusting download counts or popularity as the only signal.

## 💡 Reminder

Name-confusion checks are most useful when they produce calm review prompts and protect private naming information.

## 🧼 Clean-Code Lens

- Normalize names in one function.
- Keep similarity thresholds visible and testable.
- Use approved fixtures instead of live package-index searches.
- Separate "known approved" from "similar to approved."
- Redact or summarize internal-style package names in public outputs.

## 🧪 Practice Tasks

1. Add a lower threshold label called `weak_similarity_note`.
2. Add a redaction function for names starting with `company-`.
3. Test that `company_data_client` normalizes to `company-data-client`.
4. Write a neutral report sentence for `request`.
5. Explain why popularity alone is not a complete trust signal.

## ✅ Knowledge Check

1. What is typosquatting?
2. What is dependency confusion?
3. Why should package names be normalized before comparison?
4. Why is name similarity only a review signal?
5. Why should internal package names be handled carefully?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: similar spelling, accidental install, public package
END

CHECK 2
BEGIN
  CONSIDER: internal name, public registry, wrong source
END

CHECK 3
BEGIN
  CONSIDER: underscores, hyphens, case, consistent comparison
END

CHECK 4
BEGIN
  CONSIDER: false positives, human review, evidence
END

CHECK 5
BEGIN
  CONSIDER: dependency confusion, operational privacy, report audience
END
```

## 🔗 Resources

- [Python 3.14 `difflib`](https://docs.python.org/3.14/library/difflib.html)
- [Python Packaging User Guide: names and normalization](https://packaging.python.org/en/latest/specifications/name-normalization/)
- [OWASP CI/CD Security Risks: Dependency Chain Abuse](https://owasp.org/www-project-top-10-ci-cd-security-risks/CICD-SEC-03-Dependency-Chain-Abuse)
- [OWASP Top 10 Risks for Open Source Software](https://owasp.org/www-project-open-source-software-top-10/)

## 🧭 Takeaways

- Typosquatting and dependency confusion are name and source problems.
- Normalization makes name comparison more reliable.
- Defensive tools should label similarity without making unsupported accusations.
