def diagnose_environment(evidence: dict[str, str]) -> str:
    if evidence["prefix"] == evidence["base_prefix"]:
        return "not inside a virtual environment"
    if ".venv" not in evidence["executable"].lower():
        return "virtual environment reported, but executable path looks unexpected"
    return "project virtual environment appears active"


sample = {
    "command": "python check_setup.py",
    "executable": "C:/projects/file_organizer/.venv/Scripts/python.exe",
    "prefix": "C:/projects/file_organizer/.venv",
    "base_prefix": "C:/Python314",
}

print(diagnose_environment(sample))
