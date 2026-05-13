# Month 03: Data Modeling and Storage

## 🎯 Month Goal

By the end of this month, learners should be able to shape messy real-world information into clear Python data models, validate incoming data, store records in JSON, exchange tabular data with CSV, and build a small **contact and invoice manager** that treats user input, files, and money-like values carefully. The month is designed to teach that good storage code starts with a good model, not with random dictionaries or file formats chosen too early.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Data modeling and records | Identify entities, fields, identifiers, business rules, and relationships before writing storage code. |
| 2 | Dataclasses and type hints | Represent contacts and invoices with readable, testable Python structures. |
| 3 | Validation, JSON, and CSV | Safely load, save, import, and export structured data without trusting file contents blindly. |
| 4 | Review, tests, and capstone | Build a small contact and invoice manager with clear boundaries and exact money handling. |

## 📚 Lessons

1. `01-data-modeling-for-real-programs.md`
2. `02-dataclasses-for-structured-records.md`
3. `03-type-hints-and-validation-boundaries.md`
4. `04-json-storage-and-schema-versioning.md`
5. `05-csv-imports-exports-and-decimal-money.md`
6. `06-contact-and-invoice-manager-capstone.md`

## 🧪 Capstone

Build a **contact and invoice manager** that can:

- Store contacts with a stable identifier, name, email, and optional company.
- Store invoice lines with descriptions, quantities, and `Decimal` prices.
- Validate data before saving it or accepting imported rows.
- Save and load contacts and invoices from JSON with a clear schema version.
- Import and export invoice lines through CSV with row-level error handling.
- Keep money-like values out of binary floating-point arithmetic.
- Separate parsing, validation, storage, calculation, and display responsibilities.
- Include tests for validation, totals, JSON conversion, schema handling, and CSV parsing.

## 🧼 Quality Gates

- The learner can explain why data modeling comes before storage code.
- The learner can choose between a dictionary, dataclass, list, tuple, and mapping with reasons.
- The learner can use `@dataclass` without mutable-default bugs.
- The learner understands that type hints help readers and tools, but do not replace validation.
- The learner can reject malformed JSON and CSV data with helpful, privacy-safe errors.
- The learner can use `Decimal` for invoice-like arithmetic and explain why `float` is risky here.
- The learner can keep parsing, validation, storage, calculation, and display separate.
- The learner can explain why schema versioning matters even in a small beginner project.

## 🧭 Prerequisites And Review Links

Month 03 works best after the learner already understands functions, collections, files, and basic exceptions. This month is where Python starts to feel like professional application code instead of a sequence of isolated exercises.

| Prior Skill | Why It Matters Here | Review Point |
|---|---|---|
| Functions and small modules | Data systems become fragile when validation, storage, and printing live in one giant function. | Month 01 function design and Month 02 project structure. |
| Collections and string handling | Contacts, invoices, JSON objects, and CSV rows are all structured collections before they become domain models. | Month 01 collections and Month 02 standard-library practice. |
| Files and paths | JSON and CSV workflows depend on predictable UTF-8 handling and careful file boundaries. | Month 02 file handling and `pathlib` habits. |
| Exceptions and validation mindset | External data must be accepted intentionally or rejected clearly. | Month 01 exception basics and early boundary checks. |
| Beginner testing habits | Small storage and validation functions are safer when the learner can prove their behavior. | Month 01 simple tests and upcoming Month 05 quality work. |

> Model the truth of the data first. Only then decide how to store, import, export, and test it.

## 🗺️ Lesson-To-Capstone Map

Each lesson should remove one major source of confusion from the final contact-and-invoice manager.

| Lesson | Main Deliverable | Capstone Contribution |
|---|---|---|
| `01-data-modeling-for-real-programs.md` | Record-design worksheet | Defines entities, identifiers, required fields, and business rules before code grows |
| `02-dataclasses-for-structured-records.md` | Domain model classes | Gives the capstone readable `Contact`, `InvoiceLine`, and invoice record structures |
| `03-type-hints-and-validation-boundaries.md` | Validation rules | Separates trusted model construction from untrusted user, JSON, and CSV input |
| `04-json-storage-and-schema-versioning.md` | Persistence workflow | Teaches how to save and load records without confusing JSON shape with domain meaning |
| `05-csv-imports-exports-and-decimal-money.md` | Import/export policy | Adds row parsing, malformed-row handling, and exact invoice arithmetic |
| `06-contact-and-invoice-manager-capstone.md` | Final project | Combines models, validation, storage, exchange, tests, and README evidence |

## 🎓 Professional Study Expectations

Month 03 should feel like a small information-systems module, not only a syntax month. Learners should practice explaining the model behind the code, the trust boundary around each file, and the reason each validation rule exists.

| Assessment Area | Evidence Of Mastery |
|---|---|
| Modeling | Learner can define entities, fields, identifiers, relationships, and invariants before choosing a file format. |
| Correctness | Learner can reject malformed records and explain why each validation rule exists. |
| Persistence | Learner can save and load JSON without confusing storage shape with domain meaning. |
| Interchange | Learner can import and export CSV while treating spreadsheet rows as untrusted input. |
| Money handling | Learner uses `Decimal` and can explain why binary floating point is risky for invoice totals. |
| Testing | Learner can protect totals, validation, and serialization behavior with focused tests. |
| Privacy | Learner avoids printing full private records in logs, errors, and examples. |

## 🧾 Portfolio Evidence

By the end of the month, a strong learner should have:

- A short data model note describing `Contact`, `Invoice`, and `InvoiceLine`.
- Tests proving invalid names, emails, quantities, and prices are rejected.
- JSON examples that include a schema version and explicit conversion boundaries.
- CSV import/export examples with malformed-row handling and exact money parsing.
- A README explaining data privacy assumptions, fake sample data, and known limitations.
- A small design reflection explaining why the model uses dataclasses, dictionaries, `Decimal`, and file formats in specific places.
- A clear note about which inputs are trusted and which boundaries always require validation.

## 🧠 Common Failure Patterns To Watch

Data-modeling months often look successful on the surface while hiding design mistakes that make later maintenance painful. Review for these issues before calling the capstone complete.

| Failure Pattern | Why It Hurts | Better Habit |
|---|---|---|
| Choosing JSON or CSV structure before defining the domain model | Storage shape starts controlling business meaning | Define entities, identifiers, and rules first, then map them into files |
| Treating one dictionary as the whole architecture | Validation, storage, and calculation become tangled together | Use small dedicated records and conversion helpers with clear roles |
| Using mutable defaults in dataclasses | Instances accidentally share state | Use `field(default_factory=...)` for lists and other mutable values |
| Assuming type hints enforce correctness | Bad records still enter the system at runtime | Keep explicit validation at every untrusted boundary |
| Using `float` for invoice values | Totals can drift and trust is lost | Parse and store money-like values with `Decimal` |
| Trusting CSV rows because the file came from a spreadsheet | Missing headers, empty fields, and wrong values slip through | Treat every row as external input and report row-level problems clearly |
| Saving versionless JSON forever | Future changes become brittle or ambiguous | Include a schema version and fail clearly on unsupported shapes |
| Printing full records in debug output | Private or noisy data leaks into logs and errors | Log safe summaries, counts, and identifiers instead |

## 🧪 Suggested Assessment Rubric

Use this rubric when reviewing the Month 03 capstone or a learner's project reflection.

| Level | Description |
|---|---|
| Needs work | The project runs, but the model is vague, validation is inconsistent, or storage/import logic is mixed together. |
| Meets expectations | The project has clear records, safe validation, JSON and CSV boundaries, `Decimal` totals, and focused tests. |
| Strong | The learner can defend schema choices, validation rules, import/export behavior, and privacy decisions in plain English. |
| Professional | The learner shows calm judgment about data modeling, boundary trust, failure handling, and what belongs in version one versus later versions. |

## 👩‍🏫 Instructor Notes

- Ask learners to describe the model before they show the code. If they cannot explain identifiers, required fields, and invariants, the project is not ready.
- Review validation messages for honesty and restraint. They should explain what failed without dumping full private records into the terminal.
- Watch for quiet `float` usage in invoice math, even if the program "looks right" in a quick demo.
- Require fake sample contacts and invoice data. Storage practice should never depend on real personal or financial information.
- Keep the capstone local-first and finishable. The project is a contact-and-invoice manager for learning structured data work, not a real accounting product.

## 🔗 Core References

- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `typing` documentation](https://docs.python.org/3.14/library/typing.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
