# 05 - Testing Object-Oriented Designs

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test object behavior without depending on private implementation details.
- Use fakes to replace slow or risky dependencies.
- Write tests for invariants, transform behavior, and service coordination.
- Avoid tests that make refactoring harder.
- Connect object-oriented testing to the Month 04 capstone.

## 🧠 Layman Explanation

Testing object-oriented code is like checking a small team at work.

You do not inspect every thought in every person's head. You check whether each person does their job and whether the handoff between people works. In code, that means testing public behavior: what the object accepts, what it returns, what it changes, and what errors it raises.

> Mental model: test the promise an object makes, not every internal step it takes.

## 🌍 Why This Matters

Object-oriented code can become hard to test when objects create their own dependencies, hide side effects, or expose too much internal state. Good tests keep designs honest.

Professional teams test:

- Invariants that protect valid state.
- Pure transformations with simple input/output checks.
- Service workflows using fakes.
- Error handling around missing files or unknown plugins.
- Regression cases for bugs that must not return.

The goal is not to test every line mechanically. The goal is to protect behavior that matters.

## 📚 Testing Targets

| Target | What To Test | What To Avoid |
|---|---|---|
| Constructor | Required state is validated | Every assignment line |
| Method | Public behavior and errors | Private helper calls |
| Transform | Text input to text output | Exact loop implementation |
| Service | Dependency coordination | Real files in every test |
| Registry | Known and unknown names | Import system internals |
| File adapter | Path and overwrite behavior | Huge integration setup |

## 💻 Testing Invariants

```python
import unittest


class TextPipelineTests(unittest.TestCase):
    def test_empty_pipeline_name_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            TextPipeline("   ")

    def test_duplicate_step_is_rejected(self) -> None:
        pipeline = TextPipeline("Cleanup")
        pipeline.add_step("strip")

        with self.assertRaises(ValueError):
            pipeline.add_step(" strip ")

    def test_step_names_returns_snapshot(self) -> None:
        pipeline = TextPipeline("Cleanup")
        pipeline.add_step("strip")

        external_steps = pipeline.step_names()
        external_steps.append("lowercase")

        self.assertEqual(pipeline.step_names(), ["strip"])
```

These tests describe rules the object promises to protect.

## 🧪 Testing A Service With Fakes

```python
class UppercaseTransform:
    name = "uppercase"

    def apply(self, text: str) -> str:
        return text.upper()


class TextProcessingServiceTests(unittest.TestCase):
    def test_preview_runs_transform_without_writing(self) -> None:
        store = MemoryDocumentStore({"draft.txt": "hello team"})
        service = TextProcessingService(store, [UppercaseTransform()])

        preview = service.preview("draft.txt")

        self.assertEqual(preview, "HELLO TEAM")
        self.assertEqual(store.get_text("draft.txt"), "hello team")

    def test_process_to_writes_transformed_output(self) -> None:
        store = MemoryDocumentStore({"draft.txt": "hello team"})
        service = TextProcessingService(store, [UppercaseTransform()])

        service.process_to("draft.txt", "final.txt")

        self.assertEqual(store.get_text("final.txt"), "HELLO TEAM")
```

The tests do not create real files. They focus on service behavior: preview does not write, and process writes transformed output.

## 🧱 Test Doubles

| Test Double | Plain Meaning | Beginner Use |
|---|---|---|
| Fake | Working simple replacement | Memory store instead of file store |
| Stub | Returns prepared values | Object that always returns fixed text |
| Spy | Records calls for later checks | Store that remembers output names |
| Mock | Programmable expectation object | Useful later; can be overused |

Start with fakes. They are often easier for beginners to read than complicated mocks.

## 🔐 Reliability And Safety Checks

Object-oriented tests should protect risky boundaries:

| Risk | Test Idea |
|---|---|
| Unknown plugin name runs unexpected code | Unknown name raises a clear error |
| Preview writes output by accident | Preview leaves store unchanged |
| Transform returns non-string data | Registry or service rejects invalid transform result |
| Missing input file crashes unclearly | Store raises a meaningful exception |
| Output overwrites input | File adapter rejects same input and output path |

Tests are part of security and reliability because they make unsafe behavior harder to reintroduce.

## 🎓 Degree-Level Extension: State Tests, Interaction Tests, and Contract Tests

Object-oriented code can be tested from several angles. Choosing the wrong angle makes tests brittle.

| Test Style | Best For | Risk If Overused |
|---|---|---|
| State test | Verifying final object state or return value | May miss important collaboration behavior |
| Interaction test | Verifying one object called another object | Can overfit implementation details |
| Contract test | Verifying all implementations obey shared behavior | Requires clear shared expectations |
| Integration test | Verifying real dependencies work together | Slower and harder to diagnose |

### Contract Test Example

```python
import unittest


class UppercaseTransform:
    def apply(self, text: str) -> str:
        return text.upper()


class TransformContractTests:
    transform_class: type

    def test_transform_returns_text(self) -> None:
        transform = self.transform_class()
        result = transform.apply("Hello")
        self.assertIsInstance(result, str)


class UppercaseTransformTests(TransformContractTests, unittest.TestCase):
    transform_class = UppercaseTransform
```

This pattern is more advanced, so use it sparingly. It becomes useful when several classes promise the same behavior.

### Test Review Questions

- Am I testing behavior or private implementation?
- Does this fake behave enough like the real dependency?
- Would this test fail for the right reason?
- Do all plugin implementations share a contract test?
- Is there one small integration test for the real file boundary?

## ⚠️ Common Mistakes

- Testing private helpers directly before public behavior.
- Creating real files in every test when a fake would prove the behavior.
- Asserting every internal attribute and blocking harmless refactors.
- Writing one giant test that checks the whole app at once.
- Using mocks before understanding what behavior matters.
- Testing only successful paths and skipping error cases.

## 💡 Reminder

Good tests give you freedom to refactor because they protect behavior, not clutter.

## 🧼 Clean-Code Lens

- Name tests after expected behavior.
- Keep arrange, act, and assert sections easy to see.
- Use fakes for dependencies that are slow, risky, or external.
- Test accepted and rejected inputs.
- Keep test data small and realistic.
- Add one regression test whenever you fix a bug.

## 🧪 Advanced Practice Lab

Build a test matrix before writing more object-oriented code.

| Behavior | Test Style | Evidence |
|---|---|---|
| `TextDocument` rejects blank titles | State/error test | Constructor raises clearly |
| Transform returns text | Contract test | Every transform implementation passes |
| Service uses a store | Interaction or state test with fake | Output can be inspected without real files |
| Unknown plugin rejected | Error-path test | Registry fails before any transform runs |
| Preview mode avoids writes | State test on fake store | Saved output collection stays empty |

The matrix should prevent over-testing one easy path while forgetting failure behavior. Good OOP tests are not more complicated; they are more intentional.

## 🧪 Practice Tasks

1. Write tests for `TextPipeline` empty-name and duplicate-step errors.
2. Write a fake document store using a dictionary.
3. Test that `preview()` transforms text without writing.
4. Test that `process_to()` writes transformed output.
5. Write one test idea for an unknown plugin name.

## ✅ Knowledge Check

1. Why should tests focus on public behavior?
2. What is a fake dependency?
3. Why is a memory store useful for service tests?
4. What is the risk of testing private helper methods too heavily?
5. Which capstone behavior proves preview mode is safe?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: unittest, assertRaises, duplicate normalized name
END

TASK 2
BEGIN
  CONSIDER: dict copy, read_text, write_text, missing name
END

TASK 3
BEGIN
  CONSIDER: initial document unchanged, returned transformed text
END

TASK 4
BEGIN
  CONSIDER: output key, transformed value, service method
END

TASK 5
BEGIN
  CONSIDER: registry lookup, ValueError or KeyError policy, no import
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: promise, replacement object, no real files, refactor friction, no write during preview
END
```

## 🧑‍🏫 Seminar Discussion Prompts

Use these prompts to critique test quality:

1. Which tests prove behavior, and which tests merely freeze implementation details?
2. When is a fake clearer than a mock?
3. What contract should every transform implementation satisfy?
4. Which failure path is most likely to become a production bug if untested?
5. How would one integration test complement the unit tests without replacing them?

Learners should leave with a test matrix, not only a list of test files. The matrix makes coverage meaningful.

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `unittest.mock` documentation](https://docs.python.org/3.14/library/unittest.mock.html)
- [Python 3.14 `tempfile` documentation](https://docs.python.org/3.14/library/tempfile.html)
- [Python 3.14 Tutorial: Errors and Exceptions](https://docs.python.org/3.14/tutorial/errors.html)

## 🧭 Takeaways

- Test public promises before private implementation details.
- Fakes make object-oriented tests clearer and safer.
- Services are easier to test when dependencies are injected.
- Error-path tests protect reliability.
- Preview behavior should be tested because it prevents destructive surprises.
