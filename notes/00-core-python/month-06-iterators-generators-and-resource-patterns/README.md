# Month 06: Iterators, Generators, and Resource Patterns

## 🎯 Month Goal

By the end of this month, learners should be able to process data one item at a time, build readable transformation pipelines, manage files and other resources safely, and use simple decorators without hiding program behavior. The month builds toward a **streaming data cleanup toolkit** that reads messy records, filters and normalizes them lazily, writes a safe report, and proves the important behavior with tests.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Iteration protocol, iterables, iterators, and `next()` | Explain how `for` loops consume data without needing indexes. |
| 2 | Comprehensions, generator expressions, and lazy pipelines | Choose between eager lists and lazy streams for real tasks. |
| 3 | Generators, context managers, and resource safety | Read files safely and release resources even when errors happen. |
| 4 | Decorators, review, testing, and capstone | Build a streaming cleanup toolkit with safe boundaries and measured behavior. |

## 📚 Lessons

1. `01-iteration-protocol-and-lazy-data.md`
2. `02-comprehensions-and-generator-expressions.md`
3. `03-generators-yield-and-streaming-pipelines.md`
4. `04-context-managers-and-resource-safety.md`
5. `05-decorators-and-cross-cutting-behavior.md`
6. `06-streaming-data-cleanup-toolkit-capstone.md`

## 🧪 Capstone

Build a **streaming data cleanup toolkit** that can:

- Read UTF-8 text or CSV-like rows from a controlled input path.
- Validate each row without loading the whole file into memory.
- Normalize names, categories, dates, and numeric fields.
- Skip malformed rows while counting and reporting them.
- Write clean output to a separate controlled path.
- Use context managers for file resources.
- Use a decorator for safe timing or tracing metadata without changing business logic.
- Include focused tests for parsing, filtering, normalization, reporting, and file boundaries.

## 🧼 Quality Gates

- The learner can explain the difference between an iterable and an iterator.
- The learner can use `iter()` and `next()` to reason about what a `for` loop does.
- The learner can choose a list comprehension, set comprehension, dictionary comprehension, or generator expression intentionally.
- The learner can write a generator that yields valid records one at a time.
- The learner can use `with` statements and `contextlib` to protect resources.
- The learner can write a decorator with `functools.wraps()` and a narrow purpose.
- The learner can avoid logging raw private records while still reporting useful counts.
- The learner can test the pure transformation parts separately from file I/O.

## 🧭 Prerequisites And Review Links

Month 06 works best after the learner already understands loops, functions, modules, files, and basic testing. The goal is not to make code look clever. The goal is to make code scale to bigger input, clearer cleanup boundaries, and more reusable program structure.

| Prior Skill | Why It Matters Here | Review Point |
|---|---|---|
| Control flow and loops | Iteration builds directly on what `for` already does under the surface. | Month 01 loop lessons. |
| Functions and modularity | Generators and decorators stay readable only when functions already do one job well. | Month 01 function boundaries and Month 02 module structure. |
| Files and path handling | Lazy pipelines usually sit near file-reading and file-writing boundaries. | Month 02 file tools and Month 03 storage habits. |
| Data validation | Streaming code still needs to reject malformed records safely. | Month 03 validation and schema thinking. |
| Testing mindset | Laziness and cleanup rules are easier to trust when behavior is tested in small units. | Month 05 testing and debugging lessons. |

> Iteration tools are not advanced decoration for fancy code. They are practical ways to process real input carefully, release resources reliably, and avoid unnecessary memory use.

## 🗺️ Lesson-To-Capstone Map

Each lesson should make one part of the streaming cleanup toolkit easier to design, explain, and defend.

| Lesson | Main Deliverable | Capstone Contribution |
|---|---|---|
| `01-iteration-protocol-and-lazy-data.md` | Iteration mental model | Explains how rows can be consumed one at a time instead of indexed manually |
| `02-comprehensions-and-generator-expressions.md` | Transformation choices | Helps learners decide when to materialize cleaned results and when to stay lazy |
| `03-generators-yield-and-streaming-pipelines.md` | Pipeline design | Builds row-by-row normalization and filtering without giant temporary structures |
| `04-context-managers-and-resource-safety.md` | Cleanup boundaries | Protects file reading, output writing, and temporary resources |
| `05-decorators-and-cross-cutting-behavior.md` | Narrow wrapper behavior | Adds timing or tracing without mixing those concerns into parsing logic |
| `06-streaming-data-cleanup-toolkit-capstone.md` | Final project | Combines safe I/O, lazy processing, validation, reporting, and tests |

## 🎓 Professional Study Expectations

Month 06 should feel like the point where learners stop thinking only in terms of "a list of values" and start thinking in terms of "a flow of records through trustworthy boundaries." Professional Python work often depends on these habits long before a learner uses large frameworks.

| Assessment Area | Evidence Of Mastery |
|---|---|
| Lazy versus eager judgment | Learner can explain why a list, generator expression, or iterator was chosen for a specific task. |
| Resource safety | Learner uses `with` blocks and cleanup helpers so file handles and temporary resources are not leaked. |
| Data-pipeline structure | Learner separates reading, validation, normalization, filtering, and reporting into smaller units. |
| Failure handling | Learner can describe which bad rows are skipped, which should stop the run, and why. |
| Decorator restraint | Learner uses decorators for one narrow cross-cutting behavior instead of hiding core business rules. |
| Testing clarity | Learner can prove pipeline behavior with small focused tests instead of only manual output inspection. |
| Python 3.14 awareness | Learner uses current `contextlib`, `functools`, iterator, and generator guidance without teaching outdated habits. |

## 🧾 Portfolio Evidence

By the end of the month, a strong learner should have:

- A cleanup pipeline that can process a realistic local text or CSV-like file without loading every row into memory first.
- A short explanation of where the pipeline stays lazy and where it intentionally materializes data.
- A safe output step that uses explicit UTF-8 handling and separate input/output paths.
- At least one generator that yields validated records one at a time.
- A small decorator that adds timing or tracing without changing the business result.
- Tests or review notes that prove row rejection, output boundaries, and report summaries.
- A brief reflection on tradeoffs such as readability versus cleverness, or laziness versus easier debugging.

## 🧠 Common Failure Patterns To Watch

Streaming and resource-focused code often looks correct before it is actually safe or maintainable. Learners should review for these issues before calling the capstone finished.

| Failure Pattern | Why It Hurts | Better Habit |
|---|---|---|
| Converting everything to a list immediately | Memory use grows and laziness disappears | Materialize only when a later step truly needs all values |
| Confusing iterable with iterator | Code is harder to debug and may be consumed unexpectedly | State clearly whether an object can restart or is already in progress |
| Mixing parsing, printing, and file access | Testing becomes noisy and reuse drops | Keep boundary I/O separate from transformation logic |
| Forgetting cleanup on files or temporary resources | Handles leak and outputs become less reliable | Use `with`, `TemporaryDirectory`, or narrow context managers |
| Decorating core logic too early | Control flow becomes hidden | Write the plain function first, then add one narrow wrapper if still useful |
| Logging raw rows or private paths | Privacy and professionalism suffer | Log counts, statuses, and safe summaries instead |
| Treating generator code as automatically faster | Performance assumptions stay untested | Explain the tradeoff and measure when the workload is big enough to matter |

## 🧪 Suggested Assessment Rubric

Use this rubric when reviewing the Month 06 capstone or a learner's project reflection.

| Level | Description |
|---|---|
| Needs work | The code runs, but laziness is accidental, cleanup is unclear, or business rules are tangled with file and print logic. |
| Meets expectations | The toolkit has separated stages, safe file handling, understandable generator use, and basic tests or review evidence. |
| Strong | The learner can justify materialization points, protect privacy in logs and errors, and explain iterator/generator tradeoffs clearly. |
| Professional | The learner defends the full pipeline design, cleanup strategy, testing boundaries, and remaining limits with calm engineering judgment. |

## 👩‍🏫 Instructor Notes

- Push learners to explain why a pipeline is lazy, not just to use `yield` because it looks advanced.
- Review whether decorators actually improve clarity. In many beginner projects, an ordinary helper function is still the better answer.
- Ask for explicit boundary choices: where malformed rows are rejected, where files open and close, and where data is finally materialized.
- Treat privacy and cleanup as part of correctness. A technically working script can still be professionally weak if it leaks raw records or leaves resources unmanaged.

## 🔗 Core References

- [Python 3.14 Tutorial: Iterators](https://docs.python.org/3.14/tutorial/classes.html#iterators)
- [Python 3.14 Tutorial: Generators](https://docs.python.org/3.14/tutorial/classes.html#generators)
- [Python 3.14 Tutorial: List Comprehensions](https://docs.python.org/3.14/tutorial/datastructures.html#list-comprehensions)
- [Python 3.14 Data Model: `object.__iter__`](https://docs.python.org/3.14/reference/datamodel.html#object.__iter__)
- [Python 3.14 `itertools` documentation](https://docs.python.org/3.14/library/itertools.html)
- [Python 3.14 `contextlib` documentation](https://docs.python.org/3.14/library/contextlib.html)
- [Python 3.14 `functools` documentation](https://docs.python.org/3.14/library/functools.html)

