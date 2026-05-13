from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MatrixEntry:
    os_name: str
    python_version: str


def build_matrix(os_names: list[str], python_versions: list[str]) -> list[MatrixEntry]:
    entries: list[MatrixEntry] = []
    for os_name in os_names:
        for version in python_versions:
            entries.append(MatrixEntry(os_name, version))
    return entries


def filter_supported(entries: list[MatrixEntry]) -> list[MatrixEntry]:
    supported: list[MatrixEntry] = []
    for entry in entries:
        if entry.os_name == "windows-latest" and entry.python_version.startswith("pypy"):
            continue
        supported.append(entry)
    return supported


matrix = build_matrix(["ubuntu-latest", "windows-latest"], ["3.14", "pypy3.10"])
for entry in filter_supported(matrix):
    print(f"{entry.os_name} with Python {entry.python_version}")