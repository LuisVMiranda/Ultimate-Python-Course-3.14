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
