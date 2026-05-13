# Course Standards

These standards apply to every tutorial, curriculum map, project brief, and assessment in the course.

## Source Baseline

Use Python 3.14 documentation as the course baseline:

- [What’s New in Python 3.14](https://docs.python.org/3.14/whatsnew/3.14.html)
- [The Python Tutorial](https://docs.python.org/3.14/tutorial/index.html)
- [The Python Standard Library](https://docs.python.org/3.14/library/index.html)
- [The Python Language Reference](https://docs.python.org/3.14/reference/index.html)

When a topic depends on rapidly changing third-party tools, verify the current official documentation before writing final guidance.

## Tutorial Requirements

Every tutorial must include:

- A clear title and learning outcomes.
- A layman explanation before formal definitions.
- Context that explains why the concept matters in real work.
- Tables where comparison or retention improves.
- Quote blocks for important mental models.
- Code blocks with runnable, realistic examples.
- Reminders, warnings, and takeaways.
- Practice tasks.
- A 3-5 question knowledge check.
- An answer key made only of pointers or keywords.
- A resource list with official sources first.

## Writing Style

- Use English throughout.
- Use emojis as section markers in tutorial material.
- Explain jargon the first time it appears.
- Prefer small examples that grow into useful programs.
- Keep sections substantial enough to teach, but avoid filler.
- Use direct, practical language.

## Code Standards

Every code example should model:

- Readable names.
- Small functions.
- Low cyclomatic complexity.
- Explicit error handling where relevant.
- Safe input handling.
- Separation of concerns.
- Testable behavior.
- Avoidance of hidden global state.
- Efficient data structures.
- Race-condition awareness for concurrent code.
- Security hygiene for filesystem, network, shell, secrets, and user input.

## Python 3.14 Topics To Weave In

The course should eventually teach:

- Template string literals (`t"..."`) and safe custom interpolation.
- Deferred annotation behavior and `annotationlib`.
- `concurrent.interpreters` and `InterpreterPoolExecutor`.
- Free-threaded Python and its concurrency implications.
- `compression.zstd`.
- New `pathlib.Path` copy and move helpers.
- Asyncio introspection improvements.
- Updated `unittest` assertions.
- New and pending deprecations that affect modern code.

## Markdown Standards

- Use `.md` files.
- Use ATX headings (`#`, `##`, `###`).
- Use fenced code blocks with language identifiers.
- Keep all tutorial files under `notes/`.
- Keep governance, templates, and internal guidance under `AI/`.
- Avoid storing full solutions beside beginner tasks unless a later instructor-only folder is intentionally created.
