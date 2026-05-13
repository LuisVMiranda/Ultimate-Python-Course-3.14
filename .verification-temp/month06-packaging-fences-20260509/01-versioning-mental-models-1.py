from dataclasses import dataclass
import re


VERSION_PATTERN = re.compile(
    r"^(?P<release>[0-9]+(?:\.[0-9]+)*)"
    r"(?:(?P<pre>a|b|rc)(?P<pre_number>[0-9]+))?"
    r"(?:(?P<post>\.post[0-9]+))?"
    r"(?:(?P<dev>\.dev[0-9]+))?$"
)


@dataclass(frozen=True)
class VersionReview:
    label: str
    is_valid: bool
    kind: str
    issues: tuple[str, ...]


def review_version_label(label: str) -> VersionReview:
    issues: list[str] = []

    if label != label.strip():
        issues.append("Version must not have leading or trailing spaces")

    if label.lower().startswith("v"):
        issues.append("Project metadata version should not start with v")

    match = VERSION_PATTERN.fullmatch(label.strip())
    if not match:
        issues.append("Version should look like 1.2.0, 1.2.0rc1, 1.2.0.post1, or 1.2.0.dev1")
        return VersionReview(label=label, is_valid=False, kind="unknown", issues=tuple(issues))

    kind = "final"
    if match.group("pre"):
        kind = "pre-release"
    if match.group("post"):
        kind = "post-release"
    if match.group("dev"):
        kind = "development"

    return VersionReview(label=label, is_valid=not issues, kind=kind, issues=tuple(issues))


if __name__ == "__main__":
    samples = ["0.6.0", "v0.6.0", "0.7.0rc1", "0.6.0.post1", " 0.6.0 "]
    for sample in samples:
        review = review_version_label(sample)
        print(f"{sample!r}: {review.kind}, valid={review.is_valid}, issues={list(review.issues)}")