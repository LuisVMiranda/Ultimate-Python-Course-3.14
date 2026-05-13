from __future__ import annotations

import importlib.util


def module_available(module_name: str) -> bool:
    if not module_name or not module_name.replace("_", "").isalnum():
        raise ValueError("module_name must be a simple import name")
    return importlib.util.find_spec(module_name) is not None


def availability_report(module_names: list[str]) -> dict[str, bool]:
    return {name: module_available(name) for name in module_names}


def main() -> None:
    modules = ["json", "pathlib", "unittest", "definitely_missing_training_module"]
    for name, available in availability_report(modules).items():
        print(f"{name}: {'available' if available else 'not installed'}")


if __name__ == "__main__":
    main()
