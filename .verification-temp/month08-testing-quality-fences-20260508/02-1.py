from __future__ import annotations

import py_compile
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory


@dataclass(frozen=True)
class CompileResult:
    path: Path
    ok: bool
    message: str


def compile_python_file(path: Path) -> CompileResult:
    try:
        py_compile.compile(path, cfile=None, doraise=True, quiet=2)
    except py_compile.PyCompileError as error:
        return CompileResult(path=path, ok=False, message=error.exc_type_name)
    return CompileResult(path=path, ok=True, message="compiled")


def summarize_results(results: list[CompileResult]) -> list[str]:
    lines: list[str] = []
    for result in results:
        status = "PASS" if result.ok else "FAIL"
        lines.append(f"{status}: {result.path.name}: {result.message}")
    return lines


def main() -> None:
    with TemporaryDirectory() as temp_dir:
        project = Path(temp_dir)
        good_file = project / "good_module.py"
        bad_file = project / "bad_module.py"

        good_file.write_text("def normalize(value):\n    return value.strip().lower()\n", encoding="utf-8")
        bad_file.write_text("def broken(value)\n    return value\n", encoding="utf-8")

        results = [compile_python_file(good_file), compile_python_file(bad_file)]

    for line in summarize_results(results):
        print(line)


if __name__ == "__main__":
    main()
