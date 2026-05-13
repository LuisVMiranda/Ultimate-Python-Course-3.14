from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse
import argparse
import json


@dataclass(frozen=True)
class IndexTarget:
    name: str
    upload_url: str
    install_url: str
    allows_extra_index: bool
    intended_for_production: bool


TARGETS = (
    IndexTarget(
        name="testpypi-rehearsal",
        upload_url="https://test.pypi.org/legacy/",
        install_url="https://test.pypi.org/simple/",
        allows_extra_index=False,
        intended_for_production=False,
    ),
    IndexTarget(
        name="pypi-production",
        upload_url="https://upload.pypi.org/legacy/",
        install_url="https://pypi.org/simple/",
        allows_extra_index=False,
        intended_for_production=True,
    ),
)


def hostname(url: str) -> str:
    parsed = urlparse(url)
    return parsed.netloc.lower()


def classify_index(target: IndexTarget) -> dict[str, object]:
    upload_host = hostname(target.upload_url)
    install_host = hostname(target.install_url)
    issues: list[str] = []

    if not upload_host or not install_host:
        issues.append("Index URLs must include hosts")
    if target.allows_extra_index:
        issues.append("Extra index use must be justified before rehearsal")
    if target.name.startswith("test") and "test.pypi.org" not in {upload_host, install_host}:
        issues.append("Test target does not consistently point at TestPyPI")
    if target.intended_for_production and "test.pypi.org" in {upload_host, install_host}:
        issues.append("Production target points at TestPyPI")

    return {
        "name": target.name,
        "upload_host": upload_host,
        "install_host": install_host,
        "environment": "production" if target.intended_for_production else "rehearsal",
        "issues": issues,
        "safe_for_local_dry_run_discussion": not issues,
    }


def build_boundary_report(targets: tuple[IndexTarget, ...]) -> dict[str, object]:
    entries = [classify_index(target) for target in targets]
    return {
        "entries": entries,
        "all_targets_clear": all(not entry["issues"] for entry in entries),
        "network_calls_performed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a local index-boundary report.")
    parser.add_argument("--output", default="generated/month10-index-boundaries/report.json")
    args = parser.parse_args()

    report = build_boundary_report(TARGETS)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote {output_path}")
    return 0 if report["all_targets_clear"] else 1


if __name__ == "__main__":
    raise SystemExit(main())