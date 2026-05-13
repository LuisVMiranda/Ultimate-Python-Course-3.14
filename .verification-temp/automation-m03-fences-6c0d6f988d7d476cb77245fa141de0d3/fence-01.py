SUCCESS = 0
USAGE_ERROR = 2


def run_preview(arguments: list[str]) -> int:
    if not arguments:
        print("Usage: preview NAME")
        return USAGE_ERROR

    name = arguments[0].strip()
    if not name:
        print("Name cannot be empty.")
        return USAGE_ERROR

    print(f"Previewing work for {name}.")
    return SUCCESS


if __name__ == "__main__":
    example_exit_code = run_preview(["monthly-report"])
    print(f"Exit code: {example_exit_code}")
