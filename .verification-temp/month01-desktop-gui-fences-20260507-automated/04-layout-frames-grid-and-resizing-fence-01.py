from dataclasses import dataclass


@dataclass(frozen=True)
class FieldSpec:
    label: str
    example: str
    row: int


def converter_fields() -> list[FieldSpec]:
    return [
        FieldSpec("Celsius", "21.5", 0),
        FieldSpec("Result", "70.7 F", 1),
    ]


def demo() -> None:
    for field in converter_fields():
        print(f"row={field.row}: {field.label} example={field.example}")


if __name__ == "__main__":
    demo()
