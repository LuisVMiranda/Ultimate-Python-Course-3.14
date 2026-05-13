# 03 - Deferred Annotations and annotationlib

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain Python 3.14 deferred annotation behavior in plain language.
- Describe why forward references are easier in Python 3.14.
- Use `annotationlib.get_annotations()` with a chosen format.
- Identify security risks in annotation introspection.
- Build simple documentation metadata from trusted annotations.

## 🧠 Layman Explanation

Annotations are labels beside your code. They help tools and humans understand what kind of value a function expects or returns. Before Python 3.14, annotations were often evaluated immediately unless a future import turned them into strings. That could create awkward problems when a label mentioned a class that had not been created yet.

In Python 3.14, annotations are deferred by default. That means Python keeps enough information to evaluate them later, when somebody asks for them. The `annotationlib` module gives your program controlled ways to ask for those annotations as real values, forward-reference objects, or strings.

> Mental model: deferred annotations let Python postpone type-label evaluation until a tool actually needs the labels.

## 🌍 Why This Matters

Modern Python projects use annotations for:

- Static type checking.
- Dataclass and model documentation.
- API documentation generation.
- Validation boundaries.
- Editor assistance.
- Schema-like descriptions for internal tools.

Professional code should not confuse type hints with runtime validation. It also should not blindly introspect annotations from untrusted code. Some annotation operations can execute code. That makes annotation introspection a trusted-code activity.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Annotation | Metadata attached to a function, class, or variable | Type hints and documentation |
| Forward reference | An annotation that names something defined later | Recursive data structures and class relationships |
| Deferred evaluation | Annotation expressions are evaluated when accessed | Faster imports and fewer ordering problems |
| `Format.VALUE` | Return evaluated runtime objects | Runtime tools that need real objects |
| `Format.FORWARDREF` | Use `ForwardRef` for unresolved names | Documentation tools that can tolerate incomplete scope |
| `Format.STRING` | Return readable strings | Docs and simple reports |

## 💻 Forward Reference Example

This kind of relationship is common in trees, reports, and nested configuration:

```python
from dataclasses import dataclass, field


@dataclass(slots=True)
class ReportSection:
    title: str
    children: list[ReportSection] = field(default_factory=list)


def count_sections(section: ReportSection) -> int:
    total = 1
    for child in section.children:
        total += count_sections(child)
    return total
```

The class can refer to itself in its annotations. Python 3.14's deferred annotation behavior makes this more natural than older eager evaluation behavior.

## 💻 Reading Trusted Annotations

Use `annotationlib` when your program intentionally inspects annotations:

```python
from annotationlib import Format, get_annotations
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class FieldDoc:
    name: str
    annotation: str


def collect_field_docs(model: type[Any]) -> list[FieldDoc]:
    annotations = get_annotations(model, format=Format.STRING)
    docs: list[FieldDoc] = []

    for name, annotation in annotations.items():
        docs.append(FieldDoc(name=name, annotation=annotation))

    return docs


@dataclass(slots=True)
class SalesRecord:
    customer_id: str
    amount: float
    status: str
```

`Format.STRING` is useful for simple documentation because it avoids needing every referenced object as a final runtime value. It still belongs on trusted classes from your own program or reviewed dependencies.

## 🔐 Security and Reliability Boundary

The official documentation warns that much annotation introspection can execute arbitrary code. Treat it like importing and inspecting Python code, not like parsing a harmless text file.

| Situation | Safer Choice |
|---|---|
| Your own dataclass models | Use `annotationlib` intentionally |
| Reviewed internal package | Introspect during tests or trusted startup |
| User-uploaded Python file | Do not import and introspect it |
| User-provided annotation string | Do not evaluate it |
| Documentation generator | Prefer string or forward-reference formats when possible |

## 🧪 Annotation Metadata for Reports

A report generator can show field metadata without turning annotations into validation logic:

```python
def render_field_table(model: type[Any]) -> list[str]:
    rows: list[str] = []
    for field_doc in collect_field_docs(model):
        rows.append(f"{field_doc.name}: {field_doc.annotation}")
    return rows
```

This function is intentionally small. It reads trusted metadata and returns simple lines. Validation should still be handled by explicit parsing functions that check actual data values.

## ⚠️ Common Mistakes

- Assuming annotations validate data automatically.
- Reading `__annotations__` directly when a tool should choose an `annotationlib` format.
- Evaluating annotations from untrusted code.
- Using annotations to hide important business rules instead of writing clear validation.
- Forgetting that `from __future__ import annotations` still changes annotation behavior.
- Breaking imports by doing heavy annotation introspection at module import time.

## 💡 Reminder

Annotations describe intent. Validation checks reality.

## 🧼 Clean-Code Lens

- Keep annotation introspection in one trusted utility.
- Choose `VALUE`, `FORWARDREF`, or `STRING` based on the job.
- Avoid doing annotation-heavy work at import time.
- Keep validation functions explicit and testable.
- Document when annotations are used for display only.
- Treat imported code and introspection as security-sensitive.

## 🧪 Practice Tasks

1. Add a `ReportRun` dataclass with annotated fields for report name, generated timestamp, and output path.
2. Use `collect_field_docs()` to produce documentation lines for `ReportRun`.
3. Write a validation function for `ReportRun` data that does not rely on annotations alone.
4. Compare when `Format.STRING` and `Format.VALUE` would be appropriate.
5. Write a short warning message for a CLI option that introspects models from an import path.

## ✅ Knowledge Check

1. What changed about annotation evaluation in Python 3.14?
2. Why are forward references easier with deferred annotations?
3. What are the three main `annotationlib` formats used in this lesson?
4. Why should annotation introspection be limited to trusted code?
5. Why are annotations not a replacement for validation?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dataclass, str fields, timestamp text, Path or string path
END

TASK 2
BEGIN
  CONSIDER: get_annotations, Format.STRING, field name plus annotation text
END

TASK 3
BEGIN
  CONSIDER: required values, empty strings, allowed path location, clear errors
END

TASK 4
BEGIN
  CONSIDER: docs display versus runtime objects, unresolved references
END

TASK 5
BEGIN
  CONSIDER: trusted imports only, code execution, explicit confirmation
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: lazy evaluation, forward references, VALUE, FORWARDREF, STRING, arbitrary code risk, validation boundary
END
```

## 🔗 Resources

- [Python 3.14 `annotationlib` documentation](https://docs.python.org/3.14/library/annotationlib.html)
- [Python 3.14 What’s New: deferred annotations](https://docs.python.org/3.14/whatsnew/3.14.html#pep-649-pep-749-deferred-evaluation-of-annotations)
- [Python 3.14 Annotations Best Practices](https://docs.python.org/3.14/howto/annotations.html)
- [Python 3.14 `typing` documentation](https://docs.python.org/3.14/library/typing.html)

## 🧭 Takeaways

- Python 3.14 defers annotation evaluation by default.
- `annotationlib` lets tools request annotations in formats that match the task.
- Annotation introspection belongs on trusted code paths.
- Annotations can support documentation, but they do not validate input by themselves.
- Keep annotation utilities small, explicit, and tested.

