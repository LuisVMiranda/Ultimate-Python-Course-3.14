# 03 - Inheritance, Protocols, And Duck Typing

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain inheritance, duck typing, abstract base classes, and protocols.
- Use inheritance only when an "is a" relationship is honest.
- Define a small `Protocol` for interchangeable behavior.
- Understand what `@runtime_checkable` does and does not check.
- Choose a simple design for text transformation plugins.

## 🧠 Layman Explanation

Inheritance is family resemblance. A child class receives behavior from a parent class.

Duck typing is practical trust. If something walks like a duck and quacks like a duck, your code may not care what family tree it has. In Python, if an object has the method your code needs, it can often be used.

A protocol is a written agreement about shape: "anything with this method can be used here."

> Mental model: inheritance asks where an object came from; a protocol asks what an object can do.

## 🌍 Why This Matters

Real Python projects often need interchangeable behavior:

- A text app may support lowercase, trimming, word replacement, and line numbering.
- A storage service may save to memory during tests and files in production.
- A notification system may send email now and Slack later.
- A report generator may accept different formatters.

Beginners often reach for inheritance too quickly. Professional Python often favors small protocols and composition because they keep designs flexible without deep class trees.

## 📚 Design Choices

| Tool | Plain Meaning | Best Use | Beginner Risk |
|---|---|---|---|
| Inheritance | Child class reuses parent behavior | Honest shared base behavior | Fragile deep hierarchy |
| Abstract base class | Parent class defines required methods | Framework-like base with shared code | Too heavy too early |
| Protocol | Structural type contract | Interchangeable objects | Confusing hints with validation |
| Duck typing | Use what has the needed behavior | Simple flexible code | Late errors without tests |
| Composition | Object owns other objects | Most service designs | Requires clear boundaries |

## 💻 A Protocol For Text Transforms

```python
from typing import Protocol


class TextTransform(Protocol):
    name: str

    def apply(self, text: str) -> str:
        ...


class LowercaseTransform:
    name = "lowercase"

    def apply(self, text: str) -> str:
        return text.lower()


class StripTransform:
    name = "strip"

    def apply(self, text: str) -> str:
        return text.strip()


def run_transform(transform: TextTransform, text: str) -> str:
    return transform.apply(text)


print(run_transform(LowercaseTransform(), "Quarterly REPORT"))
print(run_transform(StripTransform(), "  keep the center  "))
```

`LowercaseTransform` and `StripTransform` do not inherit from `TextTransform`. They match the protocol because they have the expected `name` attribute and `apply()` method.

## 🧱 A Small Inheritance Example

Inheritance is useful when the child really is a specialized version of the parent:

```python
class PrefixTransform:
    def __init__(self, prefix: str) -> None:
        clean_prefix = prefix.strip()
        if not clean_prefix:
            raise ValueError("Prefix is required.")
        self.prefix = clean_prefix

    def apply(self, text: str) -> str:
        return f"{self.prefix}{text}"


class WarningPrefixTransform(PrefixTransform):
    def __init__(self) -> None:
        super().__init__("[WARNING] ")
```

This inheritance is shallow and honest: a warning prefix transform is a prefix transform with a fixed prefix.

Avoid inheritance when the relationship is only "uses a." A text processor uses transforms; it is not a transform.

## 🧪 Runtime Checks Are Limited

`@runtime_checkable` lets `isinstance()` check whether required protocol members appear to exist. It does not deeply validate type signatures or business rules.

```python
from typing import Protocol, runtime_checkable


@runtime_checkable
class RunnableTransform(Protocol):
    def apply(self, text: str) -> str:
        ...


candidate = LowercaseTransform()

if isinstance(candidate, RunnableTransform):
    print(candidate.apply("READY"))
```

Use this carefully. Runtime protocol checks can be slower than normal `isinstance()` checks and only check attribute presence. For beginner plugin systems, an explicit registry and focused tests are usually clearer.

## 🔐 Security Notes For Plugin Ideas

Plugin systems can become risky when user input controls code loading.

| Risky Idea | Safer Beginner Alternative |
|---|---|
| Import whatever module name the user types | Register known transform classes in a dictionary |
| Load plugins from a downloads folder | Keep plugins inside project code for now |
| Trust a plugin because it has `apply()` | Test plugin behavior and validate output boundaries |
| Catch every plugin exception silently | Report the plugin name and fail clearly |
| Let plugins overwrite input files | Use preview and explicit output paths |

Dynamic imports exist in Python, but this month's capstone should not use arbitrary user-controlled imports.

## 🎓 Degree-Level Extension: Substitutability and Behavioral Contracts

Inheritance and protocols are not only about method names. They are about whether one object can safely stand in for another.

| Contract Part | Question | Example For Text Transforms |
|---|---|---|
| Input expectation | What values can be accepted? | Any `str` input |
| Output promise | What must be returned? | A transformed `str` |
| Side effects | What outside state may change? | None for pure transforms |
| Error policy | What failures are acceptable? | Reject invalid configuration early |
| Performance expectation | Is it safe for large inputs? | Avoid quadratic behavior for simple transforms |

If a transform matches the method name but writes files, mutates global state, or returns bytes, it violates the behavioral contract even if a type checker is satisfied.

### Protocol Design Review

Before adding a protocol, ask:

- Do at least two concrete implementations need the same shape?
- Is the behavior promise clear enough to test?
- Are side effects allowed or forbidden?
- Does inheritance add useful shared behavior, or only coupling?
- Could a small function be a simpler plugin shape?

## ⚠️ Common Mistakes

- Building a five-level inheritance tree for simple behavior.
- Using inheritance for "has a" relationships.
- Assuming a protocol changes runtime behavior by itself.
- Using `@runtime_checkable` as full validation.
- Letting plugin names from users become module import paths.
- Skipping tests because the protocol "looks obvious."

## 💡 Reminder

Prefer the smallest contract that lets objects work together clearly.

## 🧼 Clean-Code Lens

- Use inheritance for honest specialization, not code organization alone.
- Keep protocols small: one or two required methods are often enough.
- Name protocols after capability: `TextTransform`, `DocumentStore`, `ReportWriter`.
- Keep plugin registration explicit.
- Write tests for every concrete implementation.
- Use clear errors for unknown plugin names.

## 🧪 Advanced Practice Lab

Compare three plugin designs for the text processor.

| Design | Benefit | Risk |
|---|---|---|
| Function plugins | Small and simple | Harder to attach configuration or metadata |
| Protocol-based classes | Flexible structural contract | Runtime behavior still needs tests |
| Base class inheritance | Shared helper behavior | Can create coupling too early |

Write a recommendation for the beginner capstone. A strong recommendation explains why arbitrary dynamic imports stay out of scope, how plugin names are allowlisted, and how each implementation will be tested against the same behavioral contract.

## 🧪 Practice Tasks

1. Define a `TextTransform` protocol with `name` and `apply()`.
2. Write `UppercaseTransform` and `StripTransform` classes that match the protocol.
3. Write `run_transform(transform, text)` that accepts the protocol.
4. Create a small registry mapping names to transform objects or classes.
5. Explain why the registry is safer than importing a module name typed by a user.

## ✅ Knowledge Check

1. What is the difference between inheritance and duck typing?
2. What does a `Protocol` describe?
3. Why should inheritance stay shallow in beginner designs?
4. What does `@runtime_checkable` fail to prove?
5. Why is arbitrary user-controlled plugin importing dangerous?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: Protocol, name attribute, apply text method
END

TASK 2
BEGIN
  CONSIDER: class shape, no inheritance required, return transformed text
END

TASK 3
BEGIN
  CONSIDER: parameter typed as protocol, call apply, return string
END

TASK 4
BEGIN
  CONSIDER: dictionary, known names, explicit transform choices
END

TASK 5
BEGIN
  CONSIDER: user input, code execution, allowlist, clear errors
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: family vs capability, structural contract, avoid deep trees, presence not signature, import risk
END
```

## 🧑‍🏫 Seminar Discussion Prompts

Use these prompts to keep abstraction honest:

1. What behavior does every text transform promise beyond merely having an `apply()` method?
2. When would inheritance make a plugin system easier, and when would it make it more fragile?
3. Why does a protocol help readers and tools without replacing runtime validation?
4. What tests prove that every transform obeys the same contract?
5. Why is arbitrary dynamic import a security boundary rather than just a convenience feature?

Strong answers connect substitutability, testability, and security. Weak answers focus only on avoiding repeated code.

## 🔗 Resources

- [Python 3.14 `typing.Protocol` documentation](https://docs.python.org/3.14/library/typing.html#typing.Protocol)
- [Python 3.14 `typing.runtime_checkable` documentation](https://docs.python.org/3.14/library/typing.html#typing.runtime_checkable)
- [Python 3.14 `abc` documentation](https://docs.python.org/3.14/library/abc.html)
- [Python 3.14 Tutorial: Classes and Inheritance](https://docs.python.org/3.14/tutorial/classes.html#inheritance)

## 🧭 Takeaways

- Inheritance shares behavior through a family tree.
- Protocols describe the behavior an object must provide.
- Python often works well with duck typing plus tests.
- Runtime protocol checks are limited and should not replace validation.
- Beginner plugin systems should use explicit allowlisted registration.
