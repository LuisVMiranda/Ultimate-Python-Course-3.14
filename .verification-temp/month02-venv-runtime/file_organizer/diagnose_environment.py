from dataclasses import dataclass


@dataclass(frozen=True)
class SetupEvidence:
    command: str
    executable: str
    prefix: str
    base_prefix: str


def diagnose_environment(evidence: SetupEvidence) -> str:
    if evidence.prefix == evidence.base_prefix:
        return "not inside a virtual environment"
    if ".venv" not in evidence.executable.lower():
        return "virtual environment reported, but executable path looks unexpected"
    return "project virtual environment appears active"


sample = SetupEvidence(
    command="python check_setup.py",
    executable="C:/projects/file_organizer/.venv/Scripts/python.exe",
    prefix="C:/projects/file_organizer/.venv",
    base_prefix="C:/Python314",
)

print(diagnose_environment(sample))
