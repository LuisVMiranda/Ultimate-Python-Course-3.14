from __future__ import annotations

import argparse
import unittest


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="taskcli",
        description="Preview task names.",
        allow_abbrev=False,
        color=False,
    )
    parser.add_argument("names", nargs="+")
    parser.add_argument("--uppercase", action="store_true")
    return parser


def render_tasks(names: list[str], uppercase: bool) -> str:
    cleaned = [name.strip() for name in names if name.strip()]
    if uppercase:
        cleaned = [name.upper() for name in cleaned]
    return "\n".join(f"- {name}" for name in cleaned)


def main(arguments: list[str]) -> int:
    args = build_parser().parse_args(arguments)
    print(render_tasks(args.names, args.uppercase))
    return 0


class TaskCliTests(unittest.TestCase):
    def test_parser_accepts_uppercase_flag(self) -> None:
        args = build_parser().parse_args(["review", "--uppercase"])
        self.assertEqual(["review"], args.names)
        self.assertTrue(args.uppercase)

    def test_render_tasks_filters_empty_values(self) -> None:
        result = render_tasks([" review ", "", "ship"], uppercase=False)
        self.assertEqual("- review\n- ship", result)

    def test_render_tasks_can_uppercase(self) -> None:
        result = render_tasks(["review"], uppercase=True)
        self.assertEqual("- REVIEW", result)

    def test_main_returns_success_for_valid_arguments(self) -> None:
        self.assertEqual(0, main(["review"]))


if __name__ == "__main__":
    unittest.main()
