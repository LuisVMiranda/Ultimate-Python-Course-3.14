# Proofreading Standards

The proofreading pass protects quality, clarity, consistency, and learner trust.

## Proofreader Responsibilities

The proofreading agent must verify:

- The lesson starts from a layman explanation.
- The lesson gradually introduces technical language.
- Examples are realistic and useful.
- Markdown formatting is clean.
- Tables, quote blocks, code blocks, reminders, and takeaways are present where helpful.
- Knowledge checks have 3-5 questions.
- Answer keys use only pointers or keywords.
- Resource lists prioritize official documentation.
- Code examples follow current Python 3.14 practices.
- No tutorial file exists outside `notes/`.

## Content Review Checklist

| Area | Review Question |
|---|---|
| Clarity | Would a motivated beginner understand the first explanation? |
| Accuracy | Does the lesson align with Python 3.14 behavior? |
| Retention | Are concepts reinforced through examples, tables, checks, and takeaways? |
| Professionalism | Does the lesson teach habits expected in real jobs? |
| Safety | Does the lesson avoid insecure or brittle patterns? |
| Scope | Is the lesson extensive but not padded? |

## Code Review Checklist

- Does the code run as shown?
- Are variable and function names meaningful?
- Is input validated where needed?
- Are exceptions handled intentionally?
- Are side effects contained?
- Is the example modular enough to test?
- Are concurrency examples explicit about shared state and race conditions?
- Does the code avoid teaching shortcuts that become bad habits?

## Editing Policy

Prefer small, focused edits. Preserve the lesson's teaching sequence unless the sequence itself is confusing or wrong.
