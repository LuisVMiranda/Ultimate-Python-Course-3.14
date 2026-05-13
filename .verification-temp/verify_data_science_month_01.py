from __future__ import annotations

import ast
import re
from pathlib import Path

base = Path("notes/03-data-science-analysis/month-01-data-literacy-files-rows-columns-types")
files = sorted(base.glob("*.md"))
lesson_files = [path for path in files if path.name != "README.md"]
required_sections = [
    "Learning Outcomes",
    "Layman Explanation",
    "Why This Matters",
    "Code Example",
    "Common Mistakes",
    "Reminder",
    "Clean-Code Lens",
    "Practice Tasks",
    "Knowledge Check",
    "Answer-Key Pointers",
    "Resources",
    "Takeaways",
]

failures: list[str] = []

if not files:
    failures.append("No markdown files found in month directory")

for path in files:
    if "notes" not in path.parts:
        failures.append(f"Outside notes: {path}")

for path in lesson_files:
    text = path.read_text(encoding="utf-8")
    for section in required_sections:
        if section not in text:
            failures.append(f"{path.name}: missing section {section}")

    knowledge = re.search(r"## .*Knowledge Check(?P<body>.*?)## .*Answer-Key Pointers", text, re.S)
    if not knowledge:
        failures.append(f"{path.name}: cannot locate knowledge check block")
    else:
        questions = re.findall(r"^\d+\. ", knowledge.group("body"), re.M)
        if not (3 <= len(questions) <= 5):
            failures.append(f"{path.name}: expected 3-5 knowledge questions, found {len(questions)}")

    answer = re.search(r"## .*Answer-Key Pointers(?P<body>.*?)## .*Resources", text, re.S)
    if not answer:
        failures.append(f"{path.name}: cannot locate answer key block")
    else:
        answer_body = answer.group("body")
        forbidden = ["def ", "import ", "print(", "return "]
        for token in forbidden:
            if token in answer_body:
                failures.append(f"{path.name}: answer key appears to contain solution code token {token!r}")

    resources = re.search(r"## .*Resources(?P<body>.*?)## .*Takeaways", text, re.S)
    if not resources:
        failures.append(f"{path.name}: cannot locate resources block")
    else:
        bullets = [line.strip() for line in resources.group("body").splitlines() if line.strip().startswith("-")]
        if not bullets:
            failures.append(f"{path.name}: no resources bullets")
        elif "docs.python.org/3.14" not in bullets[0]:
            failures.append(f"{path.name}: first resource is not official Python 3.14 docs")

    code_blocks = re.findall(r"```python\n(.*?)\n```", text, re.S)
    if not code_blocks:
        failures.append(f"{path.name}: no Python code blocks")
    combined = "\n\n".join(code_blocks).replace("unittest.main()", "unittest.main(argv=[''], exit=False)")
    try:
        ast.parse(combined, filename=str(path))
    except SyntaxError as error:
        failures.append(f"{path.name}: syntax error: {error}")
        continue
    namespace = {"__name__": "__main__"}
    try:
        exec(compile(combined, str(path), "exec"), namespace)
    except SystemExit as error:
        if error.code not in (0, None):
            failures.append(f"{path.name}: SystemExit {error.code}")
    except Exception as error:
        failures.append(f"{path.name}: runtime error: {type(error).__name__}: {error}")

readme = base / "README.md"
readme_text = readme.read_text(encoding="utf-8")
for name in ["Month Goal", "Study Load", "Lessons", "Capstone", "Quality Gates", "Core References"]:
    if name not in readme_text:
        failures.append(f"README.md: missing {name}")
core_refs = re.search(r"## .*Core References(?P<body>.*)", readme_text, re.S)
if core_refs:
    bullets = [line.strip() for line in core_refs.group("body").splitlines() if line.strip().startswith("-")]
    if not bullets or "docs.python.org/3.14" not in bullets[0]:
        failures.append("README.md: first core reference is not official Python 3.14 docs")
else:
    failures.append("README.md: cannot locate core references")

if failures:
    print("VERIFICATION FAILED")
    for failure in failures:
        print(f"- {failure}")
    raise SystemExit(1)

print("VERIFICATION PASSED")
print(f"Files checked: {len(files)}")
print(f"Lesson files checked: {len(lesson_files)}")
