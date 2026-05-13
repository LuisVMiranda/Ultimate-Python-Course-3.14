# 01 - Objects, Classes, And State

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain objects and classes in everyday language.
- Create a small class with an initializer, attributes, and methods.
- Tell the difference between class variables and instance variables.
- Keep mutable state from accidentally leaking between objects.
- Decide when a simple function is better than a new class.

## 🧠 Layman Explanation

An object is a thing your program can work with. A class is the blueprint for making that kind of thing.

Imagine a small office with many documents. Every document has a title and text. Some actions belong naturally with one document: count its words, rename it, or add a note. A class lets you put the document's data and close behavior in one named place.

> Mental model: a class is a blueprint; an object is one built item with its own state.

## 🌍 Why This Matters

Professional Python projects often need more structure than loose dictionaries and disconnected functions. Objects are useful when a concept has both information and behavior:

- A text document can store content and report word counts.
- A job application can track status changes.
- A shopping cart can hold items and calculate totals.
- A test fake can remember calls made by a service.
- A command object can validate options before work begins.

Object-oriented code is not automatically cleaner. It becomes useful when classes protect meaning, reduce repeated parameter passing, and make behavior easier to test.

## 📚 Core Vocabulary

| Term | Plain Meaning | Text App Example |
|---|---|---|
| Class | Blueprint for a kind of thing | `TextDocument` |
| Object | One built thing from a class | `document = TextDocument(...)` |
| Instance | Another word for one object made from a class | One document |
| Attribute | Data attached to an object | `title`, `body` |
| Method | Function attached to an object | `word_count()` |
| State | Current data inside an object | The current title and body |

## 💻 A Small Class

```python
class TextDocument:
    def __init__(self, title: str, body: str) -> None:
        clean_title = title.strip()
        if not clean_title:
            raise ValueError("Document title is required.")

        self.title = clean_title
        self.body = body

    def word_count(self) -> int:
        return len(self.body.split())

    def preview(self, limit: int = 80) -> str:
        if limit < 1:
            raise ValueError("Preview limit must be positive.")
        return self.body[:limit]


document = TextDocument(
    title="Release notes",
    body="Fixed login timeout. Added clearer invoice export messages.",
)

print(document.title)
print(document.word_count())
print(document.preview(30))
```

This class is small enough to understand. It validates the title once, stores the body, and gives names to useful document behavior.

## 🧭 Class Variables Versus Instance Variables

Class variables belong to the blueprint. Instance variables belong to one object.

| Variable Kind | Shared Across Objects? | Good Use | Risk |
|---|---:|---|---|
| Instance variable | No | `self.title`, `self.body` | Too many public details |
| Immutable class variable | Yes | `default_preview_limit = 80` | Usually low risk |
| Mutable class variable | Yes | Rare for beginners | Accidental shared state |

Avoid this beginner bug:

```python
class BadNotebook:
    notes: list[str] = []

    def add_note(self, note: str) -> None:
        self.notes.append(note)
```

Every `BadNotebook` object shares the same list. Use instance state instead:

```python
class Notebook:
    def __init__(self) -> None:
        self.notes: list[str] = []

    def add_note(self, note: str) -> None:
        clean_note = note.strip()
        if not clean_note:
            raise ValueError("Note cannot be empty.")
        self.notes.append(clean_note)
```

## 🧱 When A Function Is Enough

Do not create a class just because the course is teaching classes.

| Situation | Prefer |
|---|---|
| One calculation with no remembered state | Function |
| A value with fields but little behavior | Dataclass |
| Data plus behavior that protects rules | Class |
| Several interchangeable behaviors with same shape | Protocol plus classes |
| A workflow coordinating multiple dependencies | Service class |

```python
def normalize_whitespace(text: str) -> str:
    return " ".join(text.split())
```

This function does not need a class. It receives text, returns text, and remembers nothing.

## 🎓 Degree-Level Extension: Identity, Aliasing, and Object Lifetimes

Two variables can point to the same object. That relationship is called **aliasing**. It matters whenever an object has mutable state.

| Situation | What Happens | Risk |
|---|---|---|
| Two variables reference one object | Both names see the same state | One change surprises another caller |
| Two objects have equal data | Objects compare similarly but are separate | State changes do not cross over |
| A method returns internal mutable data | Caller can mutate object without rules | Invariants can be bypassed |
| A class variable stores a list | All instances share that list | Hidden global-like state |

### Aliasing Example

```python
first_document = TextDocument("Notes", "Draft text")
same_document = first_document

print(first_document is same_document)
```

The `is` operator checks identity: whether two names refer to the exact same object. Equality asks whether values should be considered the same. You will not use `is` often for business logic, but understanding identity prevents subtle bugs.

### Design Review Questions

- Who owns this object's state?
- Can outside code mutate internal lists or dictionaries?
- Should two objects with the same fields be treated as equal?
- How long should this object live?
- Would a function be clearer because no state needs to live anywhere?

## ⚠️ Common Mistakes

- Making a class for every noun in a sentence.
- Storing mutable lists or dictionaries as class variables by accident.
- Forgetting `self` in method definitions.
- Letting any outside code change attributes that should follow rules.
- Putting input prompts, file reading, formatting, and business logic into one class.
- Using inheritance before a simple object or function would work.

## 💡 Reminder

Use a class when it helps keep related state and behavior together.

## 🧼 Clean-Code Lens

- Give classes names that represent real concepts: `TextDocument`, `TransformRegistry`, `DocumentStore`.
- Keep methods short and action-oriented.
- Validate constructor arguments that must be true for the object to make sense.
- Avoid hidden shared mutable state.
- Prefer functions for simple stateless transformations.
- Keep input/output at the edge of the program, not inside every object.

## 🧪 Advanced Practice Lab

Review three possible designs for a note-taking feature:

| Design | When It Fits | Main Risk |
|---|---|---|
| Plain function | Normalize or format one text value | No place for meaningful state |
| Dataclass | Store title/body with little behavior | Rules may scatter elsewhere |
| Full class | Protect title/body rules and expose behavior | Can become bloated if it handles files and menus too |

Write a short recommendation for which design you would choose for `TextDocument` and why. A strong answer names the state, the behavior near that state, and the behavior that should stay outside the object.

## 🧪 Practice Tasks

1. Create a `TextDocument` class with `title`, `body`, and `word_count()`.
2. Add validation that rejects an empty title.
3. Add `line_count()` that returns the number of lines in the body.
4. Create two document objects and prove their state does not mix.
5. Write down one text helper that should stay a function instead of becoming a class.

## ✅ Knowledge Check

1. What is the difference between a class and an object?
2. Why can a mutable class variable cause surprising bugs?
3. What does `self` represent in an instance method?
4. When is a function a better design than a class?
5. Why should constructors validate required state?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: class, __init__, title, body, split, length
END

TASK 2
BEGIN
  CONSIDER: strip, empty title, ValueError
END

TASK 3
BEGIN
  CONSIDER: splitlines, empty document policy, clear return type
END

TASK 4
BEGIN
  CONSIDER: two instances, different titles, different bodies
END

TASK 5
BEGIN
  CONSIDER: no remembered state, input text, output text
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: blueprint vs instance, shared list, current object, stateless behavior, invariant
END
```

## 🧑‍🏫 Seminar Discussion Prompts

Use these prompts to test design judgment:

1. What is the difference between two names pointing at one object and two different objects with equal data?
2. When would returning a list from an object accidentally expose internal state?
3. Which behavior in the text app deserves a class, and which behavior should stay a pure function?
4. How can mutable class variables create bugs that look like random state leaks?
5. What object lifetime makes sense for a document loaded from a file, transformed, and then discarded?

Good answers use object identity, ownership, and invariants. They should not say "use classes because OOP is better."

For extra rigor, include one diagram or bullet trace showing how a document object moves through the program: created from trusted text, transformed by pure functions or transform objects, previewed, and then discarded or saved by a separate storage boundary.

## 🔗 Resources

- [Python 3.14 Tutorial: Classes](https://docs.python.org/3.14/tutorial/classes.html)
- [Python 3.14 Tutorial: Data Structures](https://docs.python.org/3.14/tutorial/datastructures.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Classes describe object blueprints; objects hold real state.
- Instance variables belong to one object.
- Mutable class variables can accidentally share data.
- Functions are still the best tool for simple stateless work.
- Good classes protect meaning instead of adding ceremony.
