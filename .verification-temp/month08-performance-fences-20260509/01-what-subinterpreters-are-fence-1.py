from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class InterpreterFeatureReport:
    python_supports_interpreter_pool: bool
    message: str


def check_interpreter_pool_support() -> InterpreterFeatureReport:
    try:
        from concurrent.futures import InterpreterPoolExecutor  # noqa: F401
    except ImportError:
        return InterpreterFeatureReport(
            python_supports_interpreter_pool=False,
            message="This Python cannot import InterpreterPoolExecutor.",
        )

    return InterpreterFeatureReport(
        python_supports_interpreter_pool=True,
        message="This Python can import InterpreterPoolExecutor.",
    )


def main() -> None:
    report = check_interpreter_pool_support()
    print(report.message)


if __name__ == "__main__":
    main()