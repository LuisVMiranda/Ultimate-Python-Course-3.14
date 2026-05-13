from __future__ import annotations

import platform
import sys
import sysconfig
from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class RuntimeConcurrencyReport:
    python_version: str
    implementation: str
    build_supports_free_threading: bool
    gil_enabled: bool | None
    gil_flag: int | None


def build_supports_free_threading() -> bool:
    return sysconfig.get_config_var("Py_GIL_DISABLED") == 1


def current_gil_enabled() -> bool | None:
    checker = getattr(sys, "_is_gil_enabled", None)
    if checker is None:
        return None
    return bool(checker())


def current_gil_flag() -> int | None:
    return getattr(sys.flags, "gil", None)


def collect_report() -> RuntimeConcurrencyReport:
    return RuntimeConcurrencyReport(
        python_version=platform.python_version(),
        implementation=platform.python_implementation(),
        build_supports_free_threading=build_supports_free_threading(),
        gil_enabled=current_gil_enabled(),
        gil_flag=current_gil_flag(),
    )


def explain_report(report: RuntimeConcurrencyReport) -> list[str]:
    notes: list[str] = []
    if report.build_supports_free_threading:
        notes.append("Build supports free threading.")
    else:
        notes.append("Build does not report free-threaded support.")

    if report.gil_enabled is True:
        notes.append("The GIL is currently enabled.")
    elif report.gil_enabled is False:
        notes.append("The GIL is currently disabled.")
    else:
        notes.append("This interpreter does not expose sys._is_gil_enabled().")

    if report.gil_flag is not None:
        notes.append(f"sys.flags.gil is {report.gil_flag}.")
    return notes


def main() -> None:
    report = collect_report()
    print(asdict(report))
    for note in explain_report(report):
        print(f"- {note}")


if __name__ == "__main__":
    main()