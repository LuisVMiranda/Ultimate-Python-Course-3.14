RISKY_PATH_MARKERS = (
    ".env",
    "secret",
    "password",
    "token",
    "private",
    "customer",
    "__pycache__",
    ".pytest_cache",
    ".venv",
)


def review_public_path(path: str) -> str:
    normalized = path.replace("\\", "/").lower()
    if any(marker in normalized for marker in RISKY_PATH_MARKERS):
        return "block-public-history"
    if normalized.startswith("generated/"):
        return "review-generated-output"
    if normalized.endswith((".md", ".py", ".toml")):
        return "likely-ok-after-review"
    return "manual-review"


paths = [
    "README.md",
    "learning_log.py",
    ".env",
    "private-reflection.md",
    "generated/public-learning-log.md",
]

for path in paths:
    print(f"{path}: {review_public_path(path)}")