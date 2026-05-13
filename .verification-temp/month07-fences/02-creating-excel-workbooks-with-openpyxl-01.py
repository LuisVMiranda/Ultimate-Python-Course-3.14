from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font


def build_operations_workbook(rows: list[dict[str, object]]) -> Workbook:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Weekly Summary"

    headers = ["Team", "Tickets Closed", "Hours", "Tickets Per Hour"]
    sheet.append(headers)
    for cell in sheet[1]:
        cell.font = Font(bold=True)

    for row_number, row in enumerate(rows, start=2):
        team = str(row["team"])
        tickets = int(row["tickets_closed"])
        hours = float(row["hours"])
        sheet.append([team, tickets, hours, f"=B{row_number}/C{row_number}"])

    sheet.freeze_panes = "A2"
    sheet.column_dimensions["A"].width = 18
    sheet.column_dimensions["B"].width = 16
    sheet.column_dimensions["C"].width = 12
    sheet.column_dimensions["D"].width = 18
    return workbook


def save_new_workbook(workbook: Workbook, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.exists():
        raise FileExistsError(f"Refusing to overwrite existing workbook: {output_path.name}")
    workbook.save(output_path)
    return output_path


if __name__ == "__main__":
    data = [
        {"team": "Support", "tickets_closed": 42, "hours": 21},
        {"team": "Operations", "tickets_closed": 35, "hours": 25},
    ]
    destination = Path("generated-office-output") / "weekly-summary.xlsx"
    saved_path = save_new_workbook(build_operations_workbook(data), destination)

    reopened = load_workbook(saved_path, data_only=False)
    print(reopened["Weekly Summary"]["D2"].value)