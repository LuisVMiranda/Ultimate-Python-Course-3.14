# 04 - Composition And Dependency Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain composition in everyday language.
- Separate core logic from file access and user interface code.
- Use protocols to describe dependencies.
- Build a service object that coordinates smaller objects.
- Recognize security and testability benefits of clear boundaries.

## 🧠 Layman Explanation

Composition means building a useful machine by connecting smaller parts.

A laptop is not one magical object. It has a screen, keyboard, battery, storage, and network card. Each part has a job. If the battery fails, you do not redesign the keyboard. In software, composition means one object uses other objects instead of inheriting everything from one giant parent.

> Mental model: composition says "has a"; inheritance says "is a."

## 🌍 Why This Matters

Most professional Python applications are not a single function. They coordinate input, validation, business rules, storage, output, logging, and tests.

Clear dependency boundaries help you:

- Test business logic without touching the real filesystem.
- Swap a memory store for a file store later.
- Keep risky user input near validation code.
- Avoid classes that know too much about the whole program.
- Explain architecture during code review or interviews.

For the Month 04 capstone, the text processor should not let every class read files, parse options, run transforms, and write output. Those responsibilities need boundaries.

## 📚 Boundary Vocabulary

| Term | Plain Meaning | Text App Example |
|---|---|---|
| Dependency | Another object or function this code needs | A document store |
| Boundary | Line between responsibilities | File access vs text transforms |
| Service | Object that coordinates a workflow | `TextProcessingService` |
| Adapter | Object that connects to outside systems | `FileDocumentStore` |
| Fake | Test replacement for a dependency | `MemoryDocumentStore` |
| Composition | Holding dependencies as attributes | Service has store and transforms |

## 💻 A Service With Dependencies

```python
from typing import Protocol


class DocumentStore(Protocol):
    def read_text(self, document_name: str) -> str:
        ...

    def write_text(self, document_name: str, text: str) -> None:
        ...


class TextTransform(Protocol):
    name: str

    def apply(self, text: str) -> str:
        ...


class TextProcessingService:
    def __init__(self, store: DocumentStore, transforms: list[TextTransform]) -> None:
        if not transforms:
            raise ValueError("At least one transform is required.")
        self._store = store
        self._transforms = list(transforms)

    def preview(self, input_name: str) -> str:
        text = self._store.read_text(input_name)
        return self._apply_transforms(text)

    def process_to(self, input_name: str, output_name: str) -> None:
        transformed = self.preview(input_name)
        self._store.write_text(output_name, transformed)

    def _apply_transforms(self, text: str) -> str:
        current = text
        for transform in self._transforms:
            current = transform.apply(current)
        return current
```

The service knows how to coordinate the workflow. It does not know whether the text came from memory, a test fake, or a real file.

## 🧪 A Memory Store For Tests

```python
class MemoryDocumentStore:
    def __init__(self, documents: dict[str, str]) -> None:
        self._documents = dict(documents)

    def read_text(self, document_name: str) -> str:
        try:
            return self._documents[document_name]
        except KeyError as error:
            raise FileNotFoundError(document_name) from error

    def write_text(self, document_name: str, text: str) -> None:
        self._documents[document_name] = text

    def get_text(self, document_name: str) -> str:
        return self._documents[document_name]
```

This fake store lets tests prove service behavior without creating real files.

## 🧱 Boundary Choices

| Responsibility | Good Place |
|---|---|
| Reading command-line options | CLI module |
| Validating allowed transform names | Registry |
| Transforming text | Transform classes |
| Coordinating read-transform-write | Service class |
| Reading and writing files | Store adapter |
| Counting words and lines | Small pure functions or report object |
| Printing user messages | CLI module |

The goal is not to create many files for no reason. The goal is to keep changes local. If file storage changes, transform classes should not change. If a new transform is added, the store should not change.

## 🔐 Security And Stability Notes

Boundaries make safer behavior easier.

| Boundary | Risk Without It | Safer Habit |
|---|---|---|
| CLI input | User text controls too much | Validate names and paths early |
| Registry | Unknown plugin code may run | Use known transform allowlist |
| File store | Accidental overwrite | Require explicit output path and checks |
| Service | Hidden side effects | Preview before writing |
| Transform | Unexpected file/network access | Keep transforms pure text-in/text-out |

For beginner projects, transforms should not read files, open network connections, run shell commands, or access secrets. They should receive text and return text.

## 🎓 Degree-Level Extension: Ports, Adapters, and Dependency Direction

Composition becomes more powerful when you can name the boundary. A **port** is the behavior your core code needs. An **adapter** is the concrete object that talks to the outside world.

| Layer | Responsibility | Example |
|---|---|---|
| Core model | Rules and transformations | Count words, transform text |
| Port | Interface the core expects | `DocumentStore` protocol |
| Adapter | Real implementation | File-based store |
| Service | Coordinates use case | Load, transform, save |
| Edge | User input/output | CLI parser and printed messages |

Good dependency direction points inward: the core should not need to know whether text came from a file, test fake, database, or web request.

### Dependency Review Prompt

```text
DEPENDENCY BOUNDARY REVIEW
Core behavior:
External systems involved:
Ports needed:
Adapters available:
Fake dependencies for tests:
Dangerous actions:
Where validation happens:
```

This is the same design thinking used in larger backend, desktop, and automation projects. The beginner version is smaller, but the principle is real.

## ⚠️ Common Mistakes

- Making one `App` class that does everything.
- Letting transform classes read and write files.
- Passing raw user input deep into the program before validation.
- Creating abstract layers that have only one use and no testing benefit.
- Hiding side effects inside methods named like simple calculations.
- Testing only the real filesystem path and making tests slow or fragile.

## 💡 Reminder

Clear boundaries make code easier to test, change, and explain.

## 🧼 Clean-Code Lens

- Use composition when an object needs another object to do work.
- Keep text transforms pure when possible.
- Put file access in one adapter.
- Inject dependencies through `__init__` instead of creating them secretly inside methods.
- Use fakes for tests and real adapters at the edge.
- Keep method names honest about side effects: `preview()` should not write.

## 🧪 Advanced Practice Lab

Draw a boundary map for the plugin-style text processor.

| Component | Core Or Edge? | Dependency Direction |
|---|---|---|
| Text transform | Core | Should not know about files or CLI arguments |
| Registry | Core boundary | Receives names and returns known transforms |
| File store | Edge adapter | Implements the store behavior with real paths |
| Service | Application layer | Coordinates transforms and stores |
| CLI | Outer edge | Parses raw user input and reports results |

Then write one paragraph explaining what should change if the file store becomes a database store later. The best answer says the service should keep the same port while only the adapter changes.

## 🧪 Practice Tasks

1. Define `DocumentStore` and `TextTransform` protocols.
2. Create `TextProcessingService.preview()` that reads and transforms text.
3. Create `process_to()` that writes only after transformation succeeds.
4. Build a `MemoryDocumentStore` for tests.
5. Draw a boundary table for the capstone modules.

## ✅ Knowledge Check

1. What is composition?
2. Why should transform classes avoid file access?
3. What is dependency injection in this lesson's service example?
4. How does a memory store make tests easier?
5. Which module should validate unknown transform names?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: Protocol, read_text, write_text, name, apply
END

TASK 2
BEGIN
  CONSIDER: read, loop transforms, return preview text
END

TASK 3
BEGIN
  CONSIDER: preview first, write output name, no partial transform
END

TASK 4
BEGIN
  CONSIDER: dict copy, missing document error, saved output lookup
END

TASK 5
BEGIN
  CONSIDER: CLI, registry, transforms, service, store, tests
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: has-a, pure transform, constructor dependency, no real files, registry
END
```

## 🧑‍🏫 Seminar Discussion Prompts

Use these prompts to evaluate boundaries:

1. Which parts of the app are core behavior, and which parts are adapters to the outside world?
2. If file storage becomes database storage, which modules should not change?
3. What dependency would you fake in a test, and why?
4. Which method names make destructive behavior obvious?
5. Where should validation happen so raw CLI input does not leak into the core?

The goal is to defend dependency direction. A good design lets outer details change without rewriting the central rules.

## 🔗 Resources

- [Python 3.14 `typing.Protocol` documentation](https://docs.python.org/3.14/library/typing.html#typing.Protocol)
- [Python 3.14 Tutorial: Classes](https://docs.python.org/3.14/tutorial/classes.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Composition connects small objects with focused jobs.
- Dependency boundaries protect testability and security.
- Services coordinate workflows without owning every detail.
- Pure transforms are easier to test and safer to reuse.
- File access belongs at the edge of the application.
