from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

root = Path.cwd()
month = root / "notes" / "08-game-development" / "month-04-2d-library-foundations"
verify = root / ".verification-temp" / "month04-game-fences-20260506-001"
verify.mkdir(parents=True, exist_ok=True)
files = [month / "README.md"] + sorted(month.glob("[0-9][0-9]-*.md"))
required = [
    "## 🎯 Learning Outcomes",
    "## 🧠 Layman Explanation",
    "## 🌍 Why This Matters",
    "## 📚 Concept Walkthrough",
    "## 💻 Code Example",
    "## ⚠️ Common Mistakes",
    "## 💡 Reminder",
    "## 🧼 Clean-Code Lens",
    "## 🧪 Practice Tasks",
    "## ✅ Knowledge Check",
    "## 🔑 Answer-Key Pointers",
    "## 🔗 Resources",
    "## 🧭 Takeaways",
]
failures: list[str] = []
python_blocks: list[tuple[Path, int, str]] = []
for path in sorted(month.glob("[0-9][0-9]-*.md")):
    text = path.read_text(encoding="utf-8")
    for marker in required:
        if marker not in text:
            failures.append(f"{path.name}: missing {marker}")
    checks = re.search(r"## ✅ Knowledge Check\n\n(?P<body>.*?)(?:\n## |\Z)", text, re.S)
    if not checks:
        failures.append(f"{path.name}: missing knowledge check body")
    else:
        questions = re.findall(r"^\d+\. ", checks.group("body"), re.M)
        if not 3 <= len(questions) <= 5:
            failures.append(f"{path.name}: expected 3-5 knowledge questions, found {len(questions)}")
    answer = re.search(r"## 🔑 Answer-Key Pointers\n\n(?P<body>.*?)(?:\n## |\Z)", text, re.S)
    if not answer or "```text" not in answer.group("body"):
        failures.append(f"{path.name}: answer key missing text fence")
    elif re.search(r"```python", answer.group("body"), re.I):
        failures.append(f"{path.name}: answer key contains python solution fence")
    resources = re.search(r"## 🔗 Resources\n\n(?P<body>.*?)(?:\n## |\Z)", text, re.S)
    if not resources:
        failures.append(f"{path.name}: missing resources")
    else:
        bullets = [line for line in resources.group("body").splitlines() if line.startswith("- ")]
        if not bullets or "docs.python.org/3.14" not in bullets[0]:
            failures.append(f"{path.name}: first resource is not official Python 3.14 docs")
    for index, block in enumerate(re.findall(r"```python\n(.*?)\n```", text, re.S), start=1):
        python_blocks.append((path, index, block))

if failures:
    print("CONTRACT FAILURES")
    print("\n".join(failures))
    sys.exit(1)

for path, index, block in python_blocks:
    script_path = verify / f"{path.stem}-block{index}.py"
    script_path.write_text(block, encoding="utf-8")
    command = ["uv", "run", "--python", "3.14", "--with", "pygame-ce", "python", str(script_path)]
    result = subprocess.run(command, cwd=root, text=True, capture_output=True)
    if result.returncode != 0:
        print(f"PYTHON FENCE FAILED: {path.name} block {index}")
        print(result.stdout)
        print(result.stderr)
        sys.exit(result.returncode)

print(f"Contract passed for {len(files)} markdown files.")
print(f"Executed {len(python_blocks)} python fences into {verify}.")
