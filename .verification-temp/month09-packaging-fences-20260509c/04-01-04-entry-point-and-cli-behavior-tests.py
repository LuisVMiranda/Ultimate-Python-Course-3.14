from collections.abc import Callable
import argparse
import io
import unittest


def normalize_project_name(name: str) -> str:
    cleaned = name.strip().lower().replace("_", "-")
    return "-".join(part for part in cleaned.split("-") if part)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="package-check")
    parser.add_argument("name", help="Distribution package name to normalize.")
    return parser


def main(argv: list[str] | None = None, writer: Callable[[str], object] = print) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    normalized = normalize_project_name(args.name)
    if not normalized:
        writer("Package name cannot be empty.")
        return 2
    writer(normalized)
    return 0


class EntryPointTests(unittest.TestCase):
    def test_main_normalizes_underscores(self) -> None:
        output = io.StringIO()
        code = main(["Ledger_Tools"], writer=lambda text: output.write(text + "\n"))
        self.assertEqual(0, code)
        self.assertEqual("ledger-tools", output.getvalue().strip())

    def test_main_rejects_blank_name(self) -> None:
        output = io.StringIO()
        code = main(["   "], writer=lambda text: output.write(text + "\n"))
        self.assertEqual(2, code)
        self.assertIn("cannot be empty", output.getvalue())


if __name__ == "__main__":
    unittest.main()
