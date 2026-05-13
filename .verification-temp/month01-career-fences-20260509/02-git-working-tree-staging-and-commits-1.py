PRIVATE_PATTERNS = (".env", "password", "secret", "private")
GENERATED_PATTERNS = ("__pycache__", ".pytest_cache", "dist/", "build/")


def classify_path(path: str) -> str:
    normalized = path.replace("\\", "/").lower()
    if any(pattern in normalized for pattern in PRIVATE_PATTERNS):
        return "private-review-required"
    if any(pattern in normalized for pattern in GENERATED_PATTERNS):
        return "generated-ignore"
    if normalized.endswith(".md") or normalized.endswith(".py"):
        return "likely-public-evidence"
    return "review-before-staging"


changed_paths = [
    "README.md",
    "learning_log.py",
    ".env",
    "__pycache__/learning_log.cpython-314.pyc",
]

for path in changed_paths:
    print(f"{path}: {classify_path(path)}")