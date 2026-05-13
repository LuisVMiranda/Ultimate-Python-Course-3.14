from __future__ import annotations

import stat
from dataclasses import dataclass


@dataclass(frozen=True)
class FileModeReview:
    path: str
    mode: int
    purpose: str


def mode_string(mode: int) -> str:
    return stat.filemode(mode)


def review_mode(item: FileModeReview) -> list[str]:
    issues: list[str] = []
    if item.purpose == "secret" and mode_string(item.mode)[7] == "r":
        issues.append("secret-like file is readable by others")
    if item.purpose == "secret" and mode_string(item.mode)[8] == "w":
        issues.append("secret-like file is writable by others")
    if item.purpose == "config" and mode_string(item.mode)[8] == "w":
        issues.append("config file is writable by others")
    if item.path.endswith((".env", ".pem", ".key")) and mode_string(item.mode)[7] == "r":
        issues.append("sensitive extension has broad read permission")
    return issues or ["mode looks reviewable for this training fixture"]


def main() -> None:
    samples = [
        FileModeReview("settings.env", stat.S_IFREG | 0o600, "secret"),
        FileModeReview("public-example.env", stat.S_IFREG | 0o644, "secret"),
        FileModeReview("service.toml", stat.S_IFREG | 0o666, "config"),
    ]
    for sample in samples:
        print(sample.path, mode_string(sample.mode), review_mode(sample))


if __name__ == "__main__":
    main()