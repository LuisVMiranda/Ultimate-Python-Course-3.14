from __future__ import annotations

import argparse
from dataclasses import dataclass
from importlib import resources
from pathlib import Path


@dataclass(frozen=True)
class ChecklistItem:
    title: str
    done: bool = False


def parse_default_items(text: str) -> list[ChecklistItem]:
    items: list[ChecklistItem] = []
    for line in text.splitlines():
        title = line.strip("- ").strip()
        if title:
            items.append(ChecklistItem(title=title))
    return items


def default_checklist_text() -> str:
    resource = resources.files("deskcheck.resources").joinpath("default_checklist.txt")
    return resource.read_text(encoding="utf-8")


def summarize_items(items: list[ChecklistItem]) -> str:
    done_count = sum(1 for item in items if item.done)
    return f"{done_count}/{len(items)} complete"


def run_checks() -> int:
    items = parse_default_items(default_checklist_text())
    if len(items) < 3:
        print("Default checklist needs at least three items.")
        return 1
    print(f"Loaded {len(items)} package resource items.")
    print(summarize_items(items))
    return 0


def show_gui() -> int:
    import tkinter as tk
    from tkinter import ttk

    items = parse_default_items(default_checklist_text())
    root = tk.Tk()
    root.title("DeskCheck")
    status = tk.StringVar(value=summarize_items(items))
    checks: list[tk.BooleanVar] = []

    frame = ttk.Frame(root, padding=12)
    frame.grid(row=0, column=0, sticky="nsew")
    root.columnconfigure(0, weight=1)

    def refresh_status() -> None:
        updated = [
            ChecklistItem(item.title, checks[index].get())
            for index, item in enumerate(items)
        ]
        status.set(summarize_items(updated))

    for index, item in enumerate(items):
        variable = tk.BooleanVar(value=item.done)
        checks.append(variable)
        ttk.Checkbutton(
            frame,
            text=item.title,
            variable=variable,
            command=refresh_status,
        ).grid(row=index, column=0, sticky="w", pady=3)

    ttk.Label(frame, textvariable=status).grid(row=len(items), column=0, sticky="w", pady=(8, 0))
    root.mainloop()
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="DeskCheck desktop checklist utility")
    parser.add_argument("--check", action="store_true", help="run package smoke checks")
    parser.add_argument("--show", action="store_true", help="open the Tkinter UI")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.show:
        return show_gui()
    return run_checks()


if __name__ == "__main__":
    raise SystemExit(main())
