# Month 04: Object-Oriented Boundaries

## 🎯 Month Goal

By the end of this month, learners should be able to use object-oriented Python to organize behavior around clear responsibilities without turning every idea into a class. The month builds toward a **plugin-style text processing app** that uses classes, protocols, composition, dependency boundaries, and tests while treating text files and plugin choices as untrusted input.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Objects, classes, state, methods, and invariants | Model small text-processing concepts with clear classes. |
| 2 | Encapsulation, inheritance, protocols, and duck typing | Choose between concrete classes, base classes, and structural contracts. |
| 3 | Composition, dependency boundaries, and tests | Build service objects that are easy to replace and verify. |
| 4 | Review, security, and capstone | Build a safe plugin-style text processing app with tests and documentation. |

## 📚 Lessons

1. `01-objects-classes-and-state.md`
2. `02-methods-encapsulation-and-invariants.md`
3. `03-inheritance-protocols-and-duck-typing.md`
4. `04-composition-and-dependency-boundaries.md`
5. `05-testing-object-oriented-designs.md`
6. `06-plugin-style-text-processor-capstone.md`

## 🧪 Capstone

Build a **plugin-style text processing app** that can:

- Read text from a controlled input path.
- Run one or more registered text transforms.
- Count lines, words, and characters.
- Preview transformed output before writing files.
- Write output only when the learner passes an explicit option.
- Reject unknown plugin names.
- Avoid importing arbitrary modules from user input.
- Include tests for transforms, registry lookup, service orchestration, and file boundaries.

## 🧼 Quality Gates

- The learner can explain object, class, instance, attribute, method, and state.
- The learner can keep invariants inside methods instead of scattering checks everywhere.
- The learner can explain when inheritance is useful and when composition is safer.
- The learner can use `Protocol` for structural contracts without confusing hints with runtime validation.
- The learner can test object-oriented code with fakes and focused assertions.
- The learner can keep file access, plugin selection, transformation logic, and CLI coordination separate.
- The learner can explain why arbitrary dynamic imports are risky in beginner plugin systems.

## 🧭 Prerequisites And Review Links

Month 04 works best after the learner already understands functions, modules, structured data, files, and beginner testing habits. This is the month where Python design starts to look like professional application architecture instead of a sequence of scripts.

| Prior Skill | Why It Matters Here | Review Point |
|---|---|---|
| Functions and modular thinking | Classes become confusing when methods are only giant script functions with `self` added. | Month 01 function design and Month 02 module boundaries. |
| Data modeling and validation | Objects need clear state, invariants, and responsibility boundaries. | Month 03 dataclasses, validation rules, and schema thinking. |
| File and path safety | The capstone reads and writes text files, so path handling cannot be mixed carelessly into every object. | Month 02 file handling and Month 03 storage boundaries. |
| Error handling habits | Methods and services need honest failures instead of hidden broken state. | Month 01 exception basics and Month 03 boundary validation. |
| Testing basics | Object-oriented code stays maintainable only when behavior can be isolated and verified. | Month 01 simple tests and the deeper testing month ahead in Month 05. |

> Good object-oriented design is not about having more classes. It is about giving each piece of state and behavior a clear home.

## 🗺️ Lesson-To-Capstone Map

Each lesson should remove one major source of confusion from the final plugin-style text processor.

| Lesson | Main Deliverable | Capstone Contribution |
|---|---|---|
| `01-objects-classes-and-state.md` | Object model sketch | Defines state, identity, and class-versus-instance responsibilities for text-processing components |
| `02-methods-encapsulation-and-invariants.md` | Invariant-protecting class methods | Keeps counters, settings, and text rules valid through controlled method boundaries |
| `03-inheritance-protocols-and-duck-typing.md` | Transform contract | Shows when a shared protocol is safer than forcing a deep inheritance tree |
| `04-composition-and-dependency-boundaries.md` | Service orchestration design | Separates registry, transforms, file access, reporting, and write decisions into replaceable parts |
| `05-testing-object-oriented-designs.md` | Focused test strategy | Proves invariants, service behavior, and transform substitution with fakes and contract-style checks |
| `06-plugin-style-text-processor-capstone.md` | Final project | Combines safe registration, text transforms, file boundaries, reporting, and test evidence |

## 🎓 Professional Study Expectations

This month should teach design judgment, not class worship. Learners should be able to defend why an object exists, where its state lives, and which boundary it protects.

| Assessment Area | Evidence Of Mastery |
|---|---|
| Object identity | Learner can explain object state, aliasing, and shared mutable-state bugs. |
| Encapsulation | Learner keeps invariants inside methods and avoids uncontrolled public mutation. |
| Design choice | Learner can choose function, dataclass, class, protocol, inheritance, or composition with reasons. |
| Substitutability | Learner can explain why compatible objects should obey the same behavioral expectations. |
| Boundaries | Learner separates text transforms, file access, plugin selection, and orchestration. |
| Testing | Learner uses focused unit tests, fakes, and contract-style checks for interchangeable behavior. |
| Security | Learner rejects arbitrary imports and treats plugin names and file paths as untrusted input. |

## 🧾 Portfolio Evidence

By the end of the month, a strong learner should have:

- A class design note explaining why each class exists.
- Tests that prove invariants cannot be bypassed through normal methods.
- A protocol or shared interface for text transforms.
- A registry that accepts known plugin names and rejects unknown names.
- A fake store or fake transform used in service tests.
- A README explaining plugin safety boundaries and extension rules.
- A short reflection describing why composition and protocols were chosen over unnecessary inheritance.

## 🧠 Common Failure Patterns To Watch

Object-oriented beginner projects often become harder to maintain because the learner confuses "using classes" with "designing boundaries." Review for these issues before calling the capstone complete.

| Failure Pattern | Why It Hurts | Better Habit |
|---|---|---|
| Creating classes for every noun in sight | The design becomes ceremonial without making responsibilities clearer | Introduce a class only when state and behavior genuinely belong together |
| Letting callers mutate internal state directly | Invariants break quietly and tests become fragile | Keep state changes behind methods or carefully controlled properties |
| Using inheritance to share a few lines of code | Subclasses inherit rules they do not actually want to obey | Prefer composition unless the behavioral contract is truly shared |
| Treating `Protocol` as runtime enforcement | Broken objects still pass through unless behavior is actually checked | Use protocols for design clarity and pair them with tests or explicit validation where needed |
| Mixing file I/O, transform logic, CLI decisions, and reporting in one class | The system becomes hard to test and replace safely | Split orchestration from storage, transforms, and output formatting |
| Loading plugins from arbitrary names or modules | The capstone drifts into unsafe dynamic execution | Keep a local registry of known transforms and reject unknown names clearly |
| Writing tests that only check happy-path output | Shared-state bugs and substitution mistakes survive unnoticed | Test invariants, rejected inputs, and interchangeable transform behavior |
| Hiding complex behavior behind magic methods or clever properties too early | Beginners lose track of what actually changes state | Keep method names explicit and side effects obvious |

## 🧪 Suggested Assessment Rubric

Use this rubric when reviewing the Month 04 capstone or a learner's design reflection.

| Level | Description |
|---|---|
| Needs work | The project runs, but class responsibilities are vague, state leaks across boundaries, or inheritance/composition choices are hard to justify. |
| Meets expectations | The project has clear objects, safe invariants, a controlled plugin registry, focused tests, and readable service boundaries. |
| Strong | The learner can defend protocol design, composition choices, test doubles, and plugin-safety rules in plain English. |
| Professional | The learner shows calm judgment about where objects help, where functions are enough, and how to keep extensibility safe without adding unnecessary complexity. |

## 👩‍🏫 Instructor Notes

- Ask learners what each class protects. If they answer only with "it stores data" or "it seemed object-oriented," the design probably needs another pass.
- Review inheritance carefully. Many beginner designs become cleaner when a shared protocol plus composition replaces a subclass hierarchy.
- Look for hidden state leaks. Returning mutable internal collections directly or exposing writeable attributes too freely usually weakens the invariant story.
- Keep plugin design local-first and safe. This month should teach controlled extension through a registry, not arbitrary module loading from user input.
- Push learners to explain the tests, not just show them. A good Month 04 project should prove both class behavior and boundary choices.

## 🔗 Core References

- [Python 3.14 Tutorial: Classes](https://docs.python.org/3.14/tutorial/classes.html)
- [Python 3.14 `typing` documentation](https://docs.python.org/3.14/library/typing.html)
- [Python 3.14 `abc` documentation](https://docs.python.org/3.14/library/abc.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `importlib` documentation](https://docs.python.org/3.14/library/importlib.html)
