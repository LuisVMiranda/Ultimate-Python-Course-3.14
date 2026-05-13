from dataclasses import dataclass


SENSITIVE_WORDS = {"password", "token", "secret", "key"}
POWERFUL_USES = {"path", "shell", "database", "html", "auth"}


@dataclass(frozen=True)
class InputCandidate:
    name: str
    source: str
    intended_use: str
    sample_value: str


def classify_input(candidate: InputCandidate) -> list[str]:
    findings: list[str] = []
    lowered_name = candidate.name.lower()
    lowered_value = candidate.sample_value.lower()

    if candidate.source in {"user", "file", "api", "environment"}:
        findings.append("Treat as untrusted until validated.")

    if candidate.intended_use in POWERFUL_USES:
        findings.append(f"High-care use: {candidate.intended_use}.")

    if any(word in lowered_name or word in lowered_value for word in SENSITIVE_WORDS):
        findings.append("Sensitive-looking data: redact in logs and reports.")

    if len(candidate.sample_value) > 80:
        findings.append("Add a length limit before processing.")

    if not findings:
        findings.append("Low obvious risk, still document expected format.")

    return findings


def main() -> None:
    fields = [
        InputCandidate("report_name", "user", "path", "../secret.txt"),
        InputCandidate("display_name", "user", "html", "Mira <admin>"),
        InputCandidate("page_size", "api", "database", "100"),
    ]
    for field in fields:
        print(field.name)
        for finding in classify_input(field):
            print(f"  - {finding}")


if __name__ == "__main__":
    main()
