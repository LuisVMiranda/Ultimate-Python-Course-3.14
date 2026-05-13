def clean_title(value: str) -> str:
    cleaned = " ".join(value.split())
    if not cleaned:
        raise ValueError("Title cannot be empty")
    return cleaned.title()
