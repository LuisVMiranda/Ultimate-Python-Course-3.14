from dataclasses import dataclass


@dataclass(frozen=True)
class FieldSpec:
    key: str
    label: str
    required: bool


FIELDS = [
    FieldSpec("name", "Name", True),
    FieldSpec("email", "Email", True),
    FieldSpec("category", "Category", True),
    FieldSpec("details", "Details", False),
]


def first_missing_required(values: dict[str, str]) -> str | None:
    for field in FIELDS:
        if field.required and not values.get(field.key, "").strip():
            return field.key
    return None


if __name__ == "__main__":
    sample = {"name": "Ari", "email": "", "category": "Billing", "details": ""}
    print(first_missing_required(sample))
