import csv
import json
from pathlib import Path


def safe_output_dir(root: Path, folder_name: str = "sensor-output") -> Path:
    if not folder_name or "/" in folder_name or "\\" in folder_name:
        raise ValueError("folder_name must be a simple local folder name")
    output = root / folder_name
    output.mkdir(parents=True, exist_ok=True)
    return output


def write_csv(path: Path, records: list[dict[str, object]]) -> None:
    if not records:
        raise ValueError("records cannot be empty")
    fieldnames = ["sample", "sensor_id", "kind", "value", "unit", "status"]
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)


def write_jsonl(path: Path, records: list[dict[str, object]]) -> None:
    if not records:
        raise ValueError("records cannot be empty")
    with path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, sort_keys=True) + "\n")


def main() -> None:
    records = [
        {"sample": 1, "sensor_id": "sim-temp-01", "kind": "temperature", "value": 22.4, "unit": "C", "status": "ok"},
        {"sample": 2, "sensor_id": "sim-temp-01", "kind": "temperature", "value": 31.1, "unit": "C", "status": "ok"},
    ]
    output = safe_output_dir(Path("."), "sensor-output")
    write_csv(output / "readings.csv", records)
    write_jsonl(output / "readings.jsonl", records)
    print(f"wrote {len(records)} records to {output.name}")


if __name__ == "__main__":
    main()
