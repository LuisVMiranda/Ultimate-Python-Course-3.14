import argparse
import json
import tkinter as tk
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog, ttk


ALLOWED_ACTIONS = ("Title Case", "Uppercase", "Lowercase", "Trim Lines")
MAX_TEXT_BYTES = 50_000


@dataclass(frozen=True)
class ToolSettings:
    default_action: str = "Title Case"
    confirm_on_clear: bool = True
    recent_file: str | None = None

    def __post_init__(self) -> None:
        if self.default_action not in ALLOWED_ACTIONS:
            raise ValueError("Unknown default action.")
        if self.recent_file is not None and not self.recent_file.strip():
            raise ValueError("Recent file cannot be blank.")


class SettingsStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> ToolSettings:
        if not self.path.exists():
            return ToolSettings()
        try:
            raw_data = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(raw_data, dict):
                raise ValueError("Settings should be an object.")
            return ToolSettings(
                default_action=str(raw_data.get("default_action", "Title Case")),
                confirm_on_clear=bool(raw_data.get("confirm_on_clear", True)),
                recent_file=raw_data.get("recent_file"),
            )
        except (OSError, json.JSONDecodeError, TypeError, ValueError):
            return ToolSettings()

    def save(self, settings: ToolSettings) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = self.path.with_suffix(".tmp")
        temp_path.write_text(json.dumps(asdict(settings), indent=2), encoding="utf-8")
        temp_path.replace(self.path)


def transform_text(text: str, action: str) -> str:
    if action == "Title Case":
        return "\n".join(line.title() for line in text.splitlines())
    if action == "Uppercase":
        return text.upper()
    if action == "Lowercase":
        return text.lower()
    if action == "Trim Lines":
        return "\n".join(line.strip() for line in text.splitlines() if line.strip())
    raise ValueError("Unknown text action.")


def validate_text_path(path: Path, must_exist: bool) -> Path:
    candidate = path.expanduser()
    if candidate.suffix.casefold() != ".txt":
        raise ValueError("Only .txt files are supported.")
    if must_exist:
        if not candidate.exists():
            raise ValueError("The selected file does not exist.")
        if not candidate.is_file():
            raise ValueError("The selected path is not a file.")
        if candidate.stat().st_size > MAX_TEXT_BYTES:
            raise ValueError("The selected file is too large for this beginner tool.")
    return candidate


def read_text_file(path: Path) -> str:
    safe_path = validate_text_path(path, must_exist=True)
    return safe_path.read_text(encoding="utf-8")


def write_text_file(path: Path, text: str) -> None:
    safe_path = validate_text_path(path, must_exist=False)
    safe_path.parent.mkdir(parents=True, exist_ok=True)
    safe_path.write_text(text, encoding="utf-8")


def decide_clear_action(has_text: bool, confirm_on_clear: bool, user_answer: bool | None) -> str:
    if not has_text:
        return "nothing_to_clear"
    if not confirm_on_clear:
        return "clear"
    if user_answer is True:
        return "clear"
    return "cancel"


class ConfigurableTextTool:
    def __init__(self, root: tk.Tk, settings_store: SettingsStore) -> None:
        self.root = root
        self.settings_store = settings_store
        self.settings = settings_store.load()
        self.action = tk.StringVar(value=self.settings.default_action)
        self.status_text = tk.StringVar(value="Ready.")

        root.title("Configurable Text Tool")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(1, weight=1)

        self.build_menu()
        self.build_body()
        self.refresh_preview()

    def build_menu(self) -> None:
        menu_bar = tk.Menu(self.root)

        file_menu = tk.Menu(menu_bar, tearoff=False)
        file_menu.add_command(label="Open...", accelerator="Ctrl+O", command=self.open_file)
        file_menu.add_command(label="Save As...", accelerator="Ctrl+S", command=self.save_as)
        file_menu.add_separator()
        file_menu.add_command(label="Clear", command=self.clear_text)
        file_menu.add_command(label="Quit", accelerator="Ctrl+Q", command=self.root.destroy)
        menu_bar.add_cascade(label="File", menu=file_menu)

        tools_menu = tk.Menu(menu_bar, tearoff=False)
        for action in ALLOWED_ACTIONS:
            tools_menu.add_radiobutton(label=action, variable=self.action, value=action, command=self.refresh_preview)
        menu_bar.add_cascade(label="Tools", menu=tools_menu)

        settings_menu = tk.Menu(menu_bar, tearoff=False)
        settings_menu.add_command(label="Use Current Action as Default", command=self.save_current_action_as_default)
        settings_menu.add_command(label="Toggle Clear Confirmation", command=self.toggle_clear_confirmation)
        settings_menu.add_command(label="Choose Default Action...", command=self.choose_default_action)
        menu_bar.add_cascade(label="Settings", menu=settings_menu)

        self.root.configure(menu=menu_bar)
        self.root.bind("<Control-o>", lambda event: self.open_file())
        self.root.bind("<Control-s>", lambda event: self.save_as())
        self.root.bind("<Control-q>", lambda event: self.root.destroy())

    def build_body(self) -> None:
        frame = ttk.Frame(self.root, padding=12)
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=1)
        frame.rowconfigure(1, weight=1)

        ttk.Label(frame, text="Input").grid(row=0, column=0, sticky="w")
        ttk.Label(frame, text="Preview").grid(row=0, column=1, sticky="w")

        self.input_text = tk.Text(frame, width=42, height=14, wrap="word")
        self.input_text.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        self.input_text.bind("<KeyRelease>", lambda event: self.refresh_preview())

        self.preview_text = tk.Text(frame, width=42, height=14, wrap="word", state="disabled")
        self.preview_text.grid(row=1, column=1, sticky="nsew")

        ttk.Label(self.root, textvariable=self.status_text, padding=(12, 0, 12, 12)).grid(row=1, column=0, sticky="w")

    def current_input(self) -> str:
        return self.input_text.get("1.0", tk.END).strip()

    def set_preview(self, text: str) -> None:
        self.preview_text.configure(state="normal")
        self.preview_text.delete("1.0", tk.END)
        self.preview_text.insert("1.0", text)
        self.preview_text.configure(state="disabled")

    def refresh_preview(self) -> None:
        try:
            self.set_preview(transform_text(self.current_input(), self.action.get()))
            self.status_text.set(f"Action: {self.action.get()}")
        except ValueError as exc:
            self.status_text.set(str(exc))

    def open_file(self) -> None:
        selected = filedialog.askopenfilename(
            parent=self.root,
            title="Open text file",
            filetypes=[("Text files", "*.txt")],
        )
        if not selected:
            return
        try:
            text = read_text_file(Path(selected))
        except (OSError, ValueError) as exc:
            messagebox.showerror("Open failed", str(exc), parent=self.root)
            return
        self.input_text.delete("1.0", tk.END)
        self.input_text.insert("1.0", text)
        self.settings = ToolSettings(self.action.get(), self.settings.confirm_on_clear, str(selected))
        self.settings_store.save(self.settings)
        self.refresh_preview()

    def save_as(self) -> None:
        selected = filedialog.asksaveasfilename(
            parent=self.root,
            title="Save preview",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt")],
        )
        if not selected:
            return
        try:
            write_text_file(Path(selected), transform_text(self.current_input(), self.action.get()))
        except (OSError, ValueError) as exc:
            messagebox.showerror("Save failed", str(exc), parent=self.root)
            return
        self.status_text.set(f"Saved preview to {Path(selected).name}.")

    def clear_text(self) -> None:
        answer: bool | None = True
        if self.settings.confirm_on_clear and self.current_input():
            answer = messagebox.askyesno("Clear text?", "Clear the current text?", parent=self.root)
        action = decide_clear_action(bool(self.current_input()), self.settings.confirm_on_clear, answer)
        if action == "clear":
            self.input_text.delete("1.0", tk.END)
            self.refresh_preview()
            self.status_text.set("Text cleared.")

    def save_current_action_as_default(self) -> None:
        self.settings = ToolSettings(self.action.get(), self.settings.confirm_on_clear, self.settings.recent_file)
        self.settings_store.save(self.settings)
        self.status_text.set(f"Default action saved: {self.action.get()}.")

    def toggle_clear_confirmation(self) -> None:
        self.settings = ToolSettings(
            self.settings.default_action,
            not self.settings.confirm_on_clear,
            self.settings.recent_file,
        )
        self.settings_store.save(self.settings)
        self.status_text.set(f"Confirm before clear: {self.settings.confirm_on_clear}.")

    def choose_default_action(self) -> None:
        choice = simpledialog.askstring(
            "Default action",
            f"Choose one: {', '.join(ALLOWED_ACTIONS)}",
            initialvalue=self.settings.default_action,
            parent=self.root,
        )
        if choice is None:
            return
        if choice not in ALLOWED_ACTIONS:
            messagebox.showerror("Invalid setting", "Choose one of the listed actions.", parent=self.root)
            return
        self.action.set(choice)
        self.save_current_action_as_default()
        self.refresh_preview()


class ConfigurableTextToolTests(unittest.TestCase):
    def test_transform_uppercase(self) -> None:
        self.assertEqual(transform_text("hello", "Uppercase"), "HELLO")

    def test_transform_trim_lines(self) -> None:
        self.assertEqual(transform_text("  one  \n\n two ", "Trim Lines"), "one\ntwo")

    def test_unknown_action_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            transform_text("hello", "Mystery")

    def test_settings_round_trip(self) -> None:
        path = Path(".generated-configurable-text-tool-tests") / "settings.json"
        store = SettingsStore(path)
        expected = ToolSettings(default_action="Lowercase", confirm_on_clear=False, recent_file="demo.txt")
        store.save(expected)
        self.assertEqual(store.load(), expected)

    def test_clear_cancel_keeps_text(self) -> None:
        self.assertEqual(decide_clear_action(True, True, False), "cancel")

    def test_text_file_round_trip(self) -> None:
        path = Path(".generated-configurable-text-tool-tests") / "sample.txt"
        write_text_file(path, "Example")
        self.assertEqual(read_text_file(path), "Example")


def run_demo(settings_path: Path, sample_path: Path) -> None:
    store = SettingsStore(settings_path)
    settings = store.load()
    text = "fictional desktop note\nreview laptop setup before friday"
    write_text_file(sample_path, text)
    transformed = transform_text(read_text_file(sample_path), settings.default_action)
    store.save(ToolSettings(default_action=settings.default_action, recent_file=str(sample_path)))
    print(f"Loaded sample text from {sample_path}.")
    print(f"Default action: {settings.default_action}")
    print(transformed)


def run_tests() -> None:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(ConfigurableTextToolTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Configurable text desktop tool")
    parser.add_argument("--show", action="store_true", help="open the desktop GUI")
    parser.add_argument("--test", action="store_true", help="run deterministic tests")
    parser.add_argument("--settings", type=Path, default=Path(".generated-desktop-gui-month05") / "settings.json")
    parser.add_argument("--sample", type=Path, default=Path(".generated-desktop-gui-month05") / "sample.txt")
    args = parser.parse_args()

    if args.test:
        run_tests()
        return

    if not args.show:
        run_demo(args.settings, args.sample)
        return

    root = tk.Tk()
    ConfigurableTextTool(root, SettingsStore(args.settings))
    root.mainloop()


if __name__ == "__main__":
    main()