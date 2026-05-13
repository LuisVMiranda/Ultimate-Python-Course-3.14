# 02 - Methods, Encapsulation, And Invariants

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain encapsulation and invariants in plain language.
- Write methods that protect object state.
- Use leading underscores as a Python privacy convention.
- Add properties only when they make code clearer.
- Keep object methods focused and testable.

## 🧠 Layman Explanation

Encapsulation means keeping the important controls close to the machine.

Think about a vending machine. You do not reach inside and move coins by hand. You use buttons and slots. The machine decides whether the payment is valid and whether an item can be released. In code, methods are the safe buttons. Directly changing every attribute from the outside is like opening the machine with a screwdriver.

An invariant is a rule that should always stay true while the object exists.

> Mental model: methods are controlled doors into an object's state.

## 🌍 Why This Matters

Professional code changes over time. If every part of the program can edit every attribute directly, rules become scattered and bugs become hard to find.

Encapsulation helps with:

- Keeping invalid data out of trusted objects.
- Making tests focus on behavior instead of internal details.
- Changing storage details without rewriting the whole program.
- Protecting privacy-sensitive values from careless display.
- Making code review easier because rules live in predictable methods.

Python does not enforce private attributes the same way some languages do. Python relies heavily on naming conventions and team discipline.

## 📚 Rules That Stay True

| Concept | Plain Meaning | Example |
|---|---|---|
| Encapsulation | Access state through clear methods | `rename()` cleans a title |
| Invariant | Rule that should always be true | Title is never empty |
| Public method | Intended for normal callers | `add_transform()` |
| Private convention | Internal detail by naming convention | `_transforms` |
| Property | Attribute-like access with method control | `document.title` |

## 💻 Protecting State With Methods

```python
class TextPipeline:
    def __init__(self, name: str) -> None:
        self._name = self._clean_name(name)
        self._steps: list[str] = []

    @property
    def name(self) -> str:
        return self._name

    def rename(self, new_name: str) -> None:
        self._name = self._clean_name(new_name)

    def add_step(self, step_name: str) -> None:
        clean_step = step_name.strip().lower()
        if not clean_step:
            raise ValueError("Step name is required.")
        if clean_step in self._steps:
            raise ValueError(f"Step already exists: {clean_step}")
        self._steps.append(clean_step)

    def step_names(self) -> list[str]:
        return list(self._steps)

    def _clean_name(self, raw_name: str) -> str:
        clean_name = raw_name.strip()
        if not clean_name:
            raise ValueError("Pipeline name is required.")
        return clean_name
```

Callers can read the name, rename through a method, add steps through a method, and receive a copy of the step list. They cannot accidentally append directly unless they ignore the underscore convention.

## 🧪 Why Return A Copy?

```python
pipeline = TextPipeline("Report cleanup")
pipeline.add_step("trim")

steps = pipeline.step_names()
steps.append("unsafe-surprise")

print(pipeline.step_names())
```

The internal `_steps` list is still safe because `step_names()` returns `list(self._steps)`, not the real internal list.

| Return Style | Result |
|---|---|
| `return self._steps` | Caller can mutate internal state |
| `return list(self._steps)` | Caller gets a snapshot copy |
| `return tuple(self._steps)` | Caller gets immutable sequence |

Use copies or immutable values when outside code should not edit your internal collection.

## 🧱 Properties Without Overuse

A property can make controlled access feel like a normal attribute:

```python
class TextDocument:
    def __init__(self, title: str, body: str) -> None:
        self._title = self._clean_title(title)
        self.body = body

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, new_title: str) -> None:
        self._title = self._clean_title(new_title)

    def _clean_title(self, raw_title: str) -> str:
        clean_title = raw_title.strip()
        if not clean_title:
            raise ValueError("Document title is required.")
        return clean_title
```

Use properties when callers should think in terms of an attribute, but the object still needs to enforce a rule. Use normal methods for actions that feel like verbs.

## 🔐 Security And Privacy Notes

Encapsulation is not encryption or access control. A leading underscore does not stop malicious code. It signals "this is internal; do not touch it casually."

| Risk | Safer Habit |
|---|---|
| Printing full private text during debugging | Print counts, IDs, or short previews |
| Returning a mutable internal list | Return a copy or tuple |
| Letting callers set any status string | Provide methods that validate allowed values |
| Storing secrets in object attributes | Avoid secrets in beginner examples; use environment/config lessons later |
| Trusting underscore privacy as security | Treat it as convention only |

## 🎓 Degree-Level Extension: Command-Query Separation

A useful design rule says: a method should either **ask** for information or **command** a change, and it should be obvious which one it does.

| Method Type | What It Does | Example |
|---|---|---|
| Query | Returns information without changing state | `total_items()` |
| Command | Changes state and may return little or nothing | `add_item(name)` |
| Risky mixture | Changes state while pretending to only answer | `get_items_and_clear()` |

This is not a law, but it is a sharp review tool. It helps learners notice when a method hides surprising side effects.

### Invariant Proof Prompt

For each class with mutable state, write:

```text
CLASS INVARIANT REVIEW
Class:
Rules that must always be true:
Methods that can change state:
Checks inside those methods:
Methods that reveal state:
Can callers mutate internal state directly?
```

This turns encapsulation into evidence. A class is not well-designed because its fields start with underscores. It is well-designed when callers cannot easily make it invalid through the public interface.

## ⚠️ Common Mistakes

- Writing getters and setters for every attribute without a real rule.
- Returning internal mutable lists directly.
- Using `_private` names and then changing them from unrelated code anyway.
- Hiding too much logic in properties that perform surprising work.
- Making one object responsible for validation, storage, CLI menus, and reports.
- Treating encapsulation as a substitute for tests.

## 💡 Reminder

An object should make valid actions easy and invalid actions hard.

## 🧼 Clean-Code Lens

- Use methods for meaningful actions: `rename`, `add_step`, `remove_step`.
- Use properties for simple controlled attributes.
- Keep helper methods private by convention with a leading underscore.
- Return copies of internal mutable collections.
- Name invariants in tests so future readers know which rules matter.
- Keep security-sensitive state out of casual string representations.

## 🧪 Advanced Practice Lab

Choose one class from this month and write an invariant proof.

| Proof Part | Example Question |
|---|---|
| Initial state | Does `__init__` create a valid object or fail clearly? |
| Mutating methods | Can each state-changing method preserve the class rules? |
| Query methods | Can callers inspect state without changing it accidentally? |
| Error policy | Are invalid changes rejected before partial mutation? |
| Test evidence | Which tests prove the invariant survives normal use? |

This lab should feel a little formal. That is the point. Encapsulation becomes much easier to reason about when learners can state exactly what the object promises.

## 🧪 Practice Tasks

1. Create a `TextPipeline` that rejects an empty name.
2. Add `add_step()` that rejects duplicate step names.
3. Add `remove_step()` with a helpful error for missing steps.
4. Make `step_names()` return a safe snapshot.
5. Write two test ideas that protect the pipeline invariants.

## ✅ Knowledge Check

1. What does encapsulation mean in Python?
2. What is an invariant?
3. Why does a leading underscore not provide real security?
4. Why should a method return a copy of an internal list?
5. When is a property clearer than a normal method?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: __init__, strip, ValueError, _name
END

TASK 2
BEGIN
  CONSIDER: normalize step, membership check, duplicate error
END

TASK 3
BEGIN
  CONSIDER: missing name, remove, clear exception message
END

TASK 4
BEGIN
  CONSIDER: list copy, tuple option, no direct internal mutation
END

TASK 5
BEGIN
  CONSIDER: empty name rejected, duplicate step rejected, snapshot cannot mutate object
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: controlled methods, always-true rule, convention only, mutation safety, attribute-like rule
END
```

## 🧑‍🏫 Seminar Discussion Prompts

Use these prompts during design review:

1. Which methods on your class are commands, and which are queries?
2. Can any public method leave the object half-mutated after an error?
3. Is returning a copy enough, or should the object return an immutable tuple?
4. Which invariant belongs in `__init__`, and which invariant belongs in a state-changing method?
5. What would a test need to prove before you trust the class in a larger project?

The discussion should produce concrete changes: clearer method names, better tests, or a shorter public interface.

## 🔗 Resources

- [Python 3.14 Tutorial: Classes](https://docs.python.org/3.14/tutorial/classes.html)
- [Python 3.14 Built-in Functions: `property`](https://docs.python.org/3.14/library/functions.html#property)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Encapsulation keeps object rules close to object state.
- Invariants are rules that should always remain true.
- Python privacy is mostly convention, not a security boundary.
- Returning copies prevents outside code from mutating internals accidentally.
- Good methods make the valid path obvious.
