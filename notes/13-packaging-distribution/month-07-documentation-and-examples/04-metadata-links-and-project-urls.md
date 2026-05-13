# Metadata Links And Project URLs

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain how README links and package metadata support each other.
- Use `[project.urls]` as public navigation metadata.
- Check that documented links avoid private or placeholder destinations.
- Keep support, source, documentation, and changelog links consistent.

## 🧠 Layman Explanation

Package metadata is the label on the box. README links are the signs inside the box. If they point to different places, users do not know where to find documentation, report issues, or inspect the source.

> Key mental model: public package links should point users to stable, intentional places.

For beginner projects, these links can be fictional placeholders in practice files. In real releases, they should be real public URLs that the maintainer is willing to support.

## 🌍 Why This Matters

When a package is published, project links can appear on package-index pages, tooling output, and documentation pages. Broken or private links create trust problems. A README that says "open an issue" should agree with metadata that exposes an issue tracker.

This is also a security habit. Public metadata must not leak private repositories, internal ticket systems, tokens, or local file paths.

## 📚 Concept Walkthrough

| Link Type | Common Metadata Key | README Role |
|---|---|---|
| Source | `Source` or `Repository` | Where users inspect code |
| Documentation | `Documentation` | Where longer guides live |
| Issues | `Issues` or `Tracker` | Where support requests go |
| Changelog | `Changelog` | What changed between versions |

## 💻 Code Example

This script checks `[project.urls]` for required public link roles and private markers.

```python
from pathlib import Path
from urllib.parse import urlparse
import json
import tomllib


REQUIRED_URL_KEYS = ("Source", "Documentation", "Issues", "Changelog")
PRIVATE_MARKERS = ("localhost", "127.0.0.1", "token", "private", "internal", "C:\\Users\\")


def create_project_with_urls(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "[project]\n"
        "name = 'ledger-tools'\n"
        "version = '0.7.0'\n\n"
        "[project.urls]\n"
        "Source = 'https://example.com/ledger-tools/source'\n"
        "Documentation = 'https://example.com/ledger-tools/docs'\n"
        "Issues = 'https://example.com/ledger-tools/issues'\n"
        "Changelog = 'https://example.com/ledger-tools/changelog'\n",
        encoding="utf-8",
    )


def is_public_http_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def review_project_urls(pyproject_path: Path) -> dict[str, object]:
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    urls = data.get("project", {}).get("urls", {})
    if not isinstance(urls, dict):
        urls = {}

    missing = [key for key in REQUIRED_URL_KEYS if key not in urls]
    non_public = [key for key, value in urls.items() if not isinstance(value, str) or not is_public_http_url(value)]
    private = [
        key
        for key, value in urls.items()
        if isinstance(value, str) and any(marker.lower() in value.lower() for marker in PRIVATE_MARKERS)
    ]
    return {
        "url_keys": sorted(urls),
        "missing_required_keys": missing,
        "non_public_urls": sorted(non_public),
        "private_marker_urls": sorted(private),
        "ready_for_metadata_review": not missing and not non_public and not private,
    }


def main() -> None:
    pyproject_path = Path("generated/month07-project-urls/pyproject.toml")
    create_project_with_urls(pyproject_path)
    print(json.dumps(review_project_urls(pyproject_path), indent=2))


if __name__ == "__main__":
    main()
```

The `example.com` domain is safe for documentation practice. A real package should use real maintained project URLs before release.

## ⚠️ Common Mistakes

- Linking to private issue trackers from public metadata.
- Using `localhost` documentation links that only work on the maintainer machine.
- Putting one URL in the README and a different support URL in metadata.
- Forgetting a changelog link after teaching users to check release notes.
- Treating metadata links as permanent when the project has moved.

## 💡 Reminder

Before release, read every public link like a user who has no access to your laptop or company network.

## 🧼 Clean-Code Lens

- Parse TOML as structured data.
- Validate URL scheme and host separately from required keys.
- Keep private-marker checks simple and visible.
- Use deterministic sorted lists in reports.
- Do not include credentials, tokens, or private hostnames in examples.

## 🧪 Practice Tasks

1. Replace the `Issues` URL with `http://localhost:8000/issues` and inspect the report.
2. Add a `Funding` URL and explain whether it should be required for this project.
3. Write a README support sentence that matches the `Issues` metadata key.
4. Add a private marker for a fictional internal domain.

## ✅ Knowledge Check

1. What is the purpose of `[project.urls]`?
2. Why should README support links match metadata links?
3. Why are localhost links wrong for public package metadata?
4. Why is `example.com` acceptable in practice lessons but not final releases?
5. What should a reviewer check before publishing metadata links?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: public navigation, source, docs, issues, changelog
END

QUESTION 2
BEGIN
  CONSIDER: user trust, support path, consistency
END

QUESTION 3
BEGIN
  CONSIDER: maintainer machine only, inaccessible to users
END

QUESTION 4
BEGIN
  CONSIDER: safe placeholder, not maintained project location
END

QUESTION 5
BEGIN
  CONSIDER: public access, privacy, correctness, stable destination
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: urllib.parse](https://docs.python.org/3.14/library/urllib.parse.html)
- [Official Python 3.14 documentation: tomllib](https://docs.python.org/3.14/library/tomllib.html)
- [Python Packaging User Guide: pyproject.toml specification](https://packaging.python.org/en/latest/specifications/pyproject-toml/)
- [Python Packaging User Guide: Well-known project URLs](https://packaging.python.org/en/latest/specifications/well-known-project-urls/)

## 🧭 Takeaways

- Project URLs are part of the package's public support surface.
- README links and metadata links should agree.
- Private or local-only URLs do not belong in public release metadata.

