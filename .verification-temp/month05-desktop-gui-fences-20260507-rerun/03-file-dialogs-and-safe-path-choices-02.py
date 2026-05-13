from pathlib import Path
from tkinter import filedialog


def ask_for_text_path(parent) -> Path | None:
    selected = filedialog.askopenfilename(
        parent=parent,
        title="Open text file",
        filetypes=[("Text files", "*.txt")],
    )
    if not selected:
        return None
    return validate_text_file_for_open(Path(selected))