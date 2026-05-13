from __future__ import annotations

from dataclasses import dataclass
import argparse
import unittest


@dataclass
class StartupProbe:
    gui_opened: bool = False
    checks_ran: bool = False


def run_headless_checks(probe: StartupProbe) -> int:
    probe.checks_ran = True
    return 0


def open_gui(probe: StartupProbe) -> int:
    probe.gui_opened = True
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Package startup router")
    parser.add_argument("--check", action="store_true", help="run headless smoke checks")
    parser.add_argument("--show", action="store_true", help="open the desktop UI")
    return parser


def route_startup(argv: list[str], probe: StartupProbe) -> int:
    args = build_parser().parse_args(argv)
    if args.show:
        return open_gui(probe)
    return run_headless_checks(probe)


class StartupRoutingTests(unittest.TestCase):
    def test_default_runs_headless_checks(self) -> None:
        probe = StartupProbe()
        exit_code = route_startup([], probe)

        self.assertEqual(exit_code, 0)
        self.assertTrue(probe.checks_ran)
        self.assertFalse(probe.gui_opened)

    def test_check_runs_headless_checks(self) -> None:
        probe = StartupProbe()
        route_startup(["--check"], probe)

        self.assertTrue(probe.checks_ran)
        self.assertFalse(probe.gui_opened)

    def test_show_routes_to_gui_path(self) -> None:
        probe = StartupProbe()
        route_startup(["--show"], probe)

        self.assertTrue(probe.gui_opened)
        self.assertFalse(probe.checks_ran)


def main() -> None:
    unittest.main(verbosity=2)


if __name__ == "__main__":
    main()