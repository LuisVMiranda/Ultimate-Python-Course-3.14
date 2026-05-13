PRIVATE_MARKERS = ("password", "secret", "token", ".env", "customer:", "home address")
INFLATED_CLAIMS = ("production ready", "guaranteed", "unbreakable", "expert-level")


def scan_public_readme(markdown: str) -> list[str]:
    lowered = markdown.lower()
    problems: list[str] = []
    for marker in PRIVATE_MARKERS:
        if marker in lowered:
            problems.append(f"private marker found: {marker}")
    for claim in INFLATED_CLAIMS:
        if claim in lowered:
            problems.append(f"inflated claim found: {claim}")
    if "## limitations" not in lowered:
        problems.append("missing limitations section")
    if "## evidence" not in lowered:
        problems.append("missing evidence section")
    return problems


readme = """# Study Ledger

## Evidence

- Includes unit tests for required fields and private-marker blocking.

## Limitations

- Local-only learning project.
- Does not sync to a remote service.
"""

print(scan_public_readme(readme))
