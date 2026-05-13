# 06 - Plugin-Style Text Processor Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Plan a small object-oriented text processing project.
- Combine classes, protocols, composition, registries, and tests.
- Build plugin-style behavior without arbitrary dynamic imports.
- Keep file access and text transformation separate.
- Define quality gates for a portfolio-ready beginner capstone.

## 🧠 Layman Explanation

The capstone is a small workshop for text.

You bring in a plain text file. You choose approved tools such as trimming whitespace, lowercasing text, numbering lines, or replacing a phrase. The app shows a preview first. Only when you explicitly ask does it write the output.

The "plugin-style" part means the app can support multiple transform tools through the same contract. It does not mean users can load random code from anywhere.

> Mental model: a safe plugin system starts as an allowlist of trusted tools with the same shape.

## 🌍 Why This Matters

This project connects object-oriented Python to job-market skills:

- Designing small classes with clear responsibilities.
- Using protocols for interchangeable behavior.
- Keeping file operations at the edge of the program.
- Testing workflows with fakes before using real files.
- Explaining security tradeoffs in a project README.
- Building an extensible design without overengineering.

This is the kind of project that can grow later into a CLI utility, batch processor, editor helper, or documentation cleanup tool.

## 📚 Project Scope

| Area | Required | Not Required Yet |
|---|---|---|
| Input | Read one UTF-8 text file | Watch folders |
| Transforms | Registered text-in/text-out tools | Third-party plugin loading |
| Registry | Allowlisted transform names | Arbitrary import paths |
| Output | Preview by default, write when explicit | In-place editing |
| Testing | Unit tests with memory store and transform tests | Full CI pipeline |
| Interface | CLI menu or simple command function | GUI |

## 🗂️ Suggested Project Layout

```text
text_processor/
  app.py
  contracts.py
  transforms.py
  registry.py
  service.py
  stores.py
  reports.py
  test_transforms.py
  test_registry.py
  test_service.py
  test_stores.py
  samples/
    messy-note.txt
```

Keep the first version small. A finished, tested app with three transforms is better than a half-built framework.

## 💻 Core Contracts

```python
from typing import Protocol


class TextTransform(Protocol):
    name: str

    def apply(self, text: str) -> str:
        ...


class DocumentStore(Protocol):
    def read_text(self, document_name: str) -> str:
        ...

    def write_text(self, document_name: str, text: str) -> None:
        ...
```

These contracts say what the service needs. They do not force every class into the same inheritance tree.

## 🧰 Transform Examples

```python
class StripTransform:
    name = "strip"

    def apply(self, text: str) -> str:
        return text.strip()


class LowercaseTransform:
    name = "lowercase"

    def apply(self, text: str) -> str:
        return text.lower()


class LineNumberTransform:
    name = "line-number"

    def apply(self, text: str) -> str:
        numbered_lines = []
        for line_number, line in enumerate(text.splitlines(), start=1):
            numbered_lines.append(f"{line_number}: {line}")
        return "\n".join(numbered_lines)
```

Each transform receives text and returns text. It does not read files, write files, parse command-line arguments, or print messages.

## 🧭 Registry Shape

```python
class TransformRegistry:
    def __init__(self, transforms: list[TextTransform]) -> None:
        self._transforms = {transform.name: transform for transform in transforms}

    def names(self) -> list[str]:
        return sorted(self._transforms)

    def get_many(self, requested_names: list[str]) -> list[TextTransform]:
        selected = []
        for name in requested_names:
            try:
                selected.append(self._transforms[name])
            except KeyError as error:
                raise ValueError(f"Unknown transform: {name}") from error
        return selected
```

This is plugin-style behavior without dynamic loading. The app can add a new transform by registering a new trusted class.

## 🧱 Service Flow

```python
class TextProcessingService:
    def __init__(self, store: DocumentStore, transforms: list[TextTransform]) -> None:
        if not transforms:
            raise ValueError("At least one transform is required.")
        self._store = store
        self._transforms = list(transforms)

    def preview(self, input_name: str) -> str:
        text = self._store.read_text(input_name)
        for transform in self._transforms:
            text = transform.apply(text)
            if not isinstance(text, str):
                raise TypeError(f"Transform returned non-text: {transform.name}")
        return text

    def write_output(self, input_name: str, output_name: str) -> None:
        if input_name == output_name:
            raise ValueError("Output must not overwrite input.")
        self._store.write_text(output_name, self.preview(input_name))
```

The service coordinates the workflow. The store handles where text lives. The transforms handle how text changes.

## 📊 Text Report Helper

```python
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class TextReport:
    line_count: int
    word_count: int
    character_count: int


def summarize_text(text: str) -> TextReport:
    return TextReport(
        line_count=len(text.splitlines()),
        word_count=len(text.split()),
        character_count=len(text),
    )
```

This helper is intentionally separate from the transform classes. Counting text is a pure calculation and does not need file access.

## 🧪 Minimum Tests

Start with behavior that must not silently break:

```python
import unittest


class TransformRegistryTests(unittest.TestCase):
    def test_unknown_transform_is_rejected(self) -> None:
        registry = TransformRegistry([StripTransform()])

        with self.assertRaises(ValueError):
            registry.get_many(["strip", "missing"])


class TextProcessingServiceTests(unittest.TestCase):
    def test_preview_does_not_write_output(self) -> None:
        store = MemoryDocumentStore({"input.txt": "  Hello Team  "})
        service = TextProcessingService(store, [StripTransform(), LowercaseTransform()])

        preview = service.preview("input.txt")

        self.assertEqual(preview, "hello team")
        self.assertEqual(store.get_text("input.txt"), "  Hello Team  ")


if __name__ == "__main__":
    unittest.main()
```

Add tests for every transform, unknown names, empty transform lists, missing input, output overwrite rejection, and report counts.

## 🔐 Security, Privacy, And Correctness Requirements

| Requirement | Reason |
|---|---|
| Use an explicit transform registry | Avoid arbitrary user-controlled imports |
| Preview before writing | Prevent accidental destructive output |
| Reject same input and output names | Avoid overwriting source text |
| Treat file paths as untrusted input | Users can mistype or point to unexpected locations |
| Keep transforms pure text-in/text-out | Reduce side effects and test complexity |
| Use fake sample text | Avoid exposing private documents |
| Fail clearly on unknown plugin names | Prevent silent partial processing |

If a future advanced version uses `importlib`, it must still use trust boundaries, documentation, tests, and clear plugin installation rules. That is intentionally outside this beginner capstone.

## 🧭 Build Plan

| Step | Build | Prove It Works |
|---|---|---|
| 1 | `TextTransform` and `DocumentStore` protocols | Type-readable contracts |
| 2 | Three transform classes | Transform unit tests |
| 3 | `TransformRegistry` | Known and unknown name tests |
| 4 | `TextProcessingService` | Memory store service tests |
| 5 | File-backed store | Temporary-file or manual smoke tests |
| 6 | CLI/app coordinator | Preview-first manual test |
| 7 | README | Explain run, test, safety, and extension rules |

## 🎓 Degree-Level Extension: Capstone Architecture Rubric

This capstone should show that the learner understands extension without losing control of the system.

| Criterion | Strong Evidence |
|---|---|
| Transform contract | Every transform accepts text and returns text without hidden file or network side effects. |
| Registry safety | Unknown plugin names are rejected; user input never becomes an import path. |
| Composition | Service code receives dependencies instead of constructing everything internally. |
| Dry-run design | Output preview is available before writing files. |
| Testability | Pure transforms, registry lookup, and service orchestration are tested separately. |
| Failure behavior | Missing files, invalid paths, unknown plugins, and write-disabled output paths are handled intentionally. |
| Documentation | README explains plugin names, safety boundaries, and how to add a known transform. |

### Threat Model Prompt

```text
PLUGIN APP THREAT MODEL
User-controlled inputs:
Files read:
Files written:
Allowed plugin names:
Rejected plugin behavior:
Secrets or private text that could leak:
Tests that prove safety boundaries:
```

This makes the capstone more than an OOP exercise. It becomes a small secure design exercise.

## ⚠️ Common Mistakes

- Letting a transform read or write files directly.
- Loading a module path typed by the user.
- Making preview mode write output as a side effect.
- Overwriting the input file in the first version.
- Catching all exceptions and printing "failed" without context.
- Adding ten transforms before testing the first three.
- Mixing project code and sample personal documents.

## 💡 Reminder

Build the smallest trusted plugin system first: contracts, allowlist, transforms, service, tests.

## 🧼 Clean-Code Lens

- Keep transform classes tiny and named after one behavior.
- Keep registry errors clear and user-facing.
- Keep file-store code separate from service logic.
- Keep the service free of command-line parsing.
- Keep tests focused on public behavior.
- Document how new transforms are added safely.

## 🧪 Advanced Practice Lab

Write a capstone design defense before implementation.

| Design Claim | Evidence To Provide |
|---|---|
| The plugin system is safe for beginners | Registry uses known names, not user-controlled imports |
| The service is testable | It accepts fake stores and transform objects |
| Transforms are pure | Unit tests show text in, text out, no file writes |
| Dry-run is real | Tests or manual checklist prove no output write happens |
| Failures are clear | Unknown plugin and bad path errors name the problem safely |

This design defense is short, but it trains a professional habit: every architectural claim should have evidence. If the README says the tool is safe, the tests and structure should make that claim believable.

## 🧪 Practice Tasks

1. Create the suggested project files.
2. Implement `StripTransform`, `LowercaseTransform`, and `LineNumberTransform`.
3. Implement `TransformRegistry` with known-name lookup and unknown-name rejection.
4. Implement `TextProcessingService.preview()` and `write_output()`.
5. Add a memory store and write service tests before creating a file-backed store.
6. Write a `README.md` that explains safety rules for adding transforms.

## ✅ Knowledge Check

1. Why is this project called plugin-style instead of a full plugin system?
2. Why should the registry use an explicit allowlist?
3. Which object should coordinate read-transform-write behavior?
4. Why should preview mode be tested?
5. What belongs in the project README's safety section?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: contracts, transforms, registry, service, stores, reports, tests, samples
END

TASK 2
BEGIN
  CONSIDER: text in, text out, no file access, one behavior per class
END

TASK 3
BEGIN
  CONSIDER: dictionary allowlist, sorted names, clear unknown error
END

TASK 4
BEGIN
  CONSIDER: read, apply transforms, reject non-text, reject overwrite
END

TASK 5
BEGIN
  CONSIDER: fake store, preview no write, process writes output, missing input
END

TASK 6
BEGIN
  CONSIDER: run command, test command, fake samples, no arbitrary imports, extension steps
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: allowlisted extensibility, avoid arbitrary code, service, destructive-safety, trusted transforms
END
```

## 🔗 Resources

- [Python 3.14 `typing.Protocol` documentation](https://docs.python.org/3.14/library/typing.html#typing.Protocol)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `importlib` documentation](https://docs.python.org/3.14/library/importlib.html)
- [Python 3.14 Tutorial: Classes](https://docs.python.org/3.14/tutorial/classes.html)

## 🧭 Takeaways

- Plugin-style design can start with simple allowlisted classes.
- Protocols describe the shape shared by transforms and stores.
- Composition keeps service workflows flexible and testable.
- Preview-first output protects learner data.
- Safe extensibility is more valuable than clever dynamic loading.
