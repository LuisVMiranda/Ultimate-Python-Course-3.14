import argparse
import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk


@dataclass(frozen=True)
class InventoryItem:
    sku: str
    name: str
    category: str
    quantity: int
    reorder_level: int

    def status(self) -> str:
        return "LOW" if self.quantity <= self.reorder_level else "OK"

    def row_values(self) -> tuple[str, str, str, str, str]:
        return (self.sku, self.name, self.category, str(self.quantity), self.status())


def sample_items() -> list[InventoryItem]:
    return [
        InventoryItem("LAB-001", "Printer labels", "Supplies", 8, 10),
        InventoryItem("OPS-014", "USB-C cable", "Equipment", 15, 5),
    ]


class InventoryTableApp:
    def __init__(self, root: tk.Tk, items: list[InventoryItem]) -> None:
        root.title("Inventory Table Demo")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        columns = ("sku", "name", "category", "quantity", "status")
        self.table = ttk.Treeview(root, columns=columns, show="headings", height=8)
        self.table.grid(row=0, column=0, sticky="nsew")

        headings = {
            "sku": "SKU",
            "name": "Name",
            "category": "Category",
            "quantity": "Quantity",
            "status": "Status",
        }
        for column, label in headings.items():
            self.table.heading(column, text=label)
            self.table.column(column, width=110, anchor="w")

        scrollbar = ttk.Scrollbar(root, orient="vertical", command=self.table.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.table.configure(yscrollcommand=scrollbar.set)
        self.refresh(items)

    def refresh(self, items: list[InventoryItem]) -> None:
        for row_id in self.table.get_children():
            self.table.delete(row_id)
        for item in items:
            self.table.insert("", tk.END, values=item.row_values())


def print_demo(items: list[InventoryItem]) -> None:
    for item in items:
        print(" | ".join(item.row_values()))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true", help="open the Tkinter table")
    args = parser.parse_args()
    items = sample_items()

    if not args.show:
        print_demo(items)
        return

    root = tk.Tk()
    InventoryTableApp(root, items)
    root.mainloop()


if __name__ == "__main__":
    main()