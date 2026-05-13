# Month 01: Programming Foundations

## 🎯 Month Goal

By the end of this month, a complete beginner should understand how Python programs are written, run, debugged, and shaped into small useful tools. The month ends with a personal task and notes tracker that uses values, variables, control flow, functions, collections, files, error handling, and basic tests.

This month is not about memorizing syntax. It is about building the first reliable mental model for how instructions become behavior on a real computer.

> Study rule: every program has three stories: what the learner intended, what the code actually says, and what Python actually did. Debugging means comparing those stories with evidence.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Mental models, setup, values, variables, and types | Run Python 3.14 programs and explain basic data. |
| 2 | Control flow, input, loops, and decisions | Build interactive command-line flows with validation. |
| 3 | Functions, modularity, collections, files, and errors | Organize useful scripts around reusable behavior and safe file habits. |
| 4 | Testing, debugging, review, and capstone | Build and verify a small real-world project. |

## 📚 Lessons

1. `01-mental-models-and-setup.md`
2. `02-values-variables-and-types.md`
3. `03-control-flow-and-user-input.md`
4. `04-functions-and-modularity.md`
5. `05-collections-files-and-errors.md`
6. `06-testing-debugging-and-capstone.md`

## 🧩 Lesson-To-Capstone Map

| Lesson | Main Skill | Capstone Contribution |
|---|---|---|
| `01-mental-models-and-setup.md` | running Python, reading environment evidence, keeping a clean workspace | prove the tracker runs with the intended Python interpreter and project folder |
| `02-values-variables-and-types.md` | meaning, conversion, and validation of small values | keep task titles, priorities, and note text predictable |
| `03-control-flow-and-user-input.md` | branching, loops, and input boundaries | drive the terminal menu without trusting raw user input |
| `04-functions-and-modularity.md` | small helpers and clear contracts | separate parsing, formatting, state updates, and display work |
| `05-collections-files-and-errors.md` | task records, JSON storage, and file/path boundaries | save and load the tracker safely with a stable data shape |
| `06-testing-debugging-and-capstone.md` | helper tests, traceback reading, and project review | prove core behavior and explain failures with evidence |

## 🧭 Prerequisites

Learners can start this month with no programming background. They should still bring these habits:

- Read instructions carefully before typing.
- Keep practice files in one course workspace instead of scattering them across the computer.
- Use fictional practice data, not passwords, private notes, customer records, financial records, or real personal identifiers.
- Be willing to run tiny experiments and write down what changed.
- Ask "what did Python receive?" before assuming "Python is broken."

## 🧠 Foundation Mental Model

| Idea | Beginner Question | Professional Habit |
|---|---|---|
| Program | "What steps should happen?" | Write instructions in a clear order and test one behavior at a time. |
| Value | "What information am I working with?" | Keep meaning, type, and units clear. |
| Branch | "Which path should run?" | Validate input before trusting it. |
| Function | "What task deserves a name?" | Separate calculation from input and output. |
| Collection | "How do I store many related things?" | Choose a data shape that matches the job. |
| File | "What survives after the program exits?" | Treat file paths and saved data as boundaries that can fail. |
| Test | "How do I know it still works?" | Check behavior with small repeatable examples. |

## 📆 Weekly Evidence Checklist

| Week | Evidence To Produce | Review Questions |
|---|---|---|
| 1 | A working `hello.py`, a version check, and a short note explaining current directory. | Can the learner prove which Python version ran the file? |
| 2 | A small input-driven script with at least one validation branch. | What happens when the user types an empty value, bad number, or unexpected option? |
| 3 | A script split into small functions and a JSON or text file practice example. | Can the calculation be reused without reading from the terminal? |
| 4 | A personal task and notes tracker capstone with a few basic tests and a debugging journal. | Does the learner know what was tested, what was not, and why? |

## 🛡️ Safety And Reliability Standards

- Keep all practice files inside a dedicated course folder.
- Never paste secrets, private names, real notes, or production data into beginner examples.
- Prefer fictional tasks such as `Read chapter`, `Practice loop`, and `Review tests`.
- When reading or writing files, use explicit filenames and check what folder the program is running from.
- Do not silence errors with broad `except` blocks just to make the program look successful.
- Keep user input at the edge of the program. Convert and validate it before passing it deeper.
- Write tests for small behavior before trying to test a whole interactive program.

## 🧪 Capstone

Build a **personal task and notes tracker** that can:

- Add tasks.
- Mark tasks as done.
- Save tasks to a JSON file.
- Load existing tasks.
- Show a clean task summary.
- Handle invalid user input.
- Include basic tests for core behavior.

The first version should stay intentionally small. It does not need accounts, networking, encryption, a database, cloud sync, a GUI, or real personal data. Those are later-course concerns.

## 🧼 Assessment Rubric

| Level | What The Work Shows |
|---|---|
| Needs revision | The script only works when copied exactly, mixes all behavior into one long block, or loses data without explanation. |
| Meets expectations | The tracker can add, list, complete, save, and load fictional tasks and notes with understandable errors. |
| Strong | Core behavior lives in small functions, file operations are cautious, and tests cover normal and invalid cases. |
| Portfolio-ready foundation | The learner can explain the design, show test output, describe limitations, and identify what would need review before real use. |

## 🧼 Instructor Notes

- Reward evidence over confidence. A beginner who can explain a failed run clearly is progressing.
- Ask learners to predict output before running code, then compare the prediction with the result.
- Keep the capstone terminal-based. A GUI, web app, or mobile app would hide the foundational Python behavior this month needs to teach.
- Treat file-writing examples as reliability lessons from the start: paths, missing files, invalid JSON, and permissions are normal programming concerns.
- Check whether learners can describe their code in everyday language before asking for more features.

## 🎓 University-Level Study Expectations

This month is still beginner-friendly, but it should already feel more serious than a toy syntax tour. A strong learner should be able to explain why the program is shaped a certain way, not only copy the lines that make it work.

| Assessment Area | Evidence Of Mastery |
|---|---|
| Mental models | Learner can explain what Python executed, what data changed, and what evidence proves it. |
| Boundaries | Learner treats terminal input, file contents, and file paths as outside data that needs validation. |
| Structure | Learner can justify why parsing, formatting, storage, and menu logic live in different functions. |
| Persistence | Learner can explain the JSON shape and what happens on first run, broken data, or missing files. |
| Debugging | Learner can read a traceback, shrink a bug to a small reproducer, and record the real fix. |
| Professional judgment | Learner can name at least a few limits of the Month 01 tracker without pretending it is production-ready. |

## 💼 Portfolio Evidence

By the end of the month, learners should be able to show:

- A short README explaining how to run the task and notes tracker.
- A few fictional sample tasks and expected output.
- A few fictional sample notes and expected output.
- A note explaining how saved data is stored.
- A small test file or test transcript for core behavior.
- A debugging journal entry that records one real mistake, the evidence, and the fix.
- A limitations section naming what the program does not protect against yet.

## 🧼 Quality Gates

- The learner can explain what a program, variable, function, collection, file, exception, and test are.
- The learner can write small programs without copying line-by-line.
- The learner can debug common beginner errors using tracebacks, print checks, and smaller examples.
- The learner can separate input/output from calculation logic.
- The learner can use official Python documentation as a reference.
- The learner can avoid unsafe beginner habits such as storing private data in examples, hiding all exceptions, and editing random files outside the course workspace.

## 🔗 Core References

- [Python 3.14 Tutorial](https://docs.python.org/3.14/tutorial/index.html)
- [Python 3.14 Tutorial: Using the Python Interpreter](https://docs.python.org/3.14/tutorial/interpreter.html)
- [Python 3.14 Tutorial: An Informal Introduction to Python](https://docs.python.org/3.14/tutorial/introduction.html)
- [Python 3.14 Tutorial: Errors and Exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
