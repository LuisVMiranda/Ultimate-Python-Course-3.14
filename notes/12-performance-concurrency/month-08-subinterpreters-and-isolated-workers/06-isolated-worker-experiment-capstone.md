# Isolated Worker Experiment Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local isolated-worker experiment around fictional text batches.
- Use `InterpreterPoolExecutor` when available and a clearly labeled fallback otherwise.
- Keep worker inputs, outputs, and reports privacy-aware.
- Run deterministic tests without live systems or machine-specific speed claims.

## 🧠 Layman Explanation

This capstone is a small lab bench. You place fictional support messages into batches, ask workers to analyze each batch, and collect one report. If Python 3.14 interpreter workers are available, the lab uses them. If not, the lab uses a thread fallback so you can still practice the structure.

The point is not to prove that subinterpreters are always faster. The point is to practice the shape of safe isolated work: small messages, top-level worker functions, explicit results, one parent-owned report, and tests.

> Key mental model: the capstone tests boundaries first and performance claims later.

## 🌍 Why This Matters

Many professional workloads look like this: analyze independent records, avoid sharing mutable state, summarize findings, and leave a reviewable report. Subinterpreters can be a candidate when the work is CPU-heavy and data messages are simple. A production team would still benchmark against a sequential version and a process pool before deciding.

| Requirement | Capstone Choice | Professional Reason |
|---|---|---|
| Local-only data | Built-in fictional support messages | Avoids private or live data. |
| Simple boundaries | Tuple batches of strings and tuple results | Keeps worker messages shareable. |
| Parent-owned output | One JSON report under `generated/` | Avoids multiple workers writing the same file. |
| Fallback behavior | Thread executor fallback | Keeps learning possible without hiding differences. |
| Deterministic tests | `--test` mode | Protects future refactors. |

## 📚 Concept Walkthrough

| Part | Responsibility | Common Failure |
|---|---|---|
| Batch builder | Split messages into bounded chunks. | Creating empty batches or huge messages. |
| Worker | Analyze one batch and return a plain tuple summary. | Mutating shared state or logging raw text. |
| Executor selector | Choose interpreter pool or fallback. | Pretending fallback has the same isolation. |
| Reporter | Write one privacy-aware report. | Saving raw private messages unnecessarily. |
| Tests | Verify logic and integration. | Depending on timing or CPU speed. |

## 💻 Complete Capstone

Save this as `isolated_worker_experiment.py`. Run the demo with `python isolated_worker_experiment.py`. Run tests with `python isolated_worker_experiment.py --test`.

```python
from __future__ import annotations

import argparse
import json
import tempfile
import unittest
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from hashlib import sha256
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class BatchResult:
    batch_id: int
    messages: int
    words: int
    refund_mentions: int
    urgent_mentions: int
    digest_prefix: str


RawBatchResult = tuple[int, int, int, int, int, str]


def normalize_words(text: str) -> list[str]:
    cleaned = text.lower().replace("-", " ")
    return [word.strip(".,!?;:()[]{}\"'") for word in cleaned.split() if word.strip()]


def analyze_batch(batch: tuple[int, tuple[str, ...]]) -> RawBatchResult:
    batch_id, messages = batch
    if batch_id < 1:
        raise ValueError("batch_id must be positive")
    if not messages:
        raise ValueError("batch must contain at least one message")

    counter: Counter[str] = Counter()
    digest = sha256()
    for message in messages:
        words = normalize_words(message)
        counter.update(words)
        digest.update(" ".join(words).encode("utf-8"))
        for _ in range(250):
            digest.update(digest.digest())

    return (
        batch_id,
        len(messages),
        sum(counter.values()),
        counter["refund"],
        counter["urgent"],
        digest.hexdigest()[:16],
    )


def build_batch_result(raw: RawBatchResult) -> BatchResult:
    batch_id, messages, words, refund_mentions, urgent_mentions, digest_prefix = raw
    return BatchResult(
        batch_id=batch_id,
        messages=messages,
        words=words,
        refund_mentions=refund_mentions,
        urgent_mentions=urgent_mentions,
        digest_prefix=digest_prefix,
    )


def build_batches(messages: list[str], batch_size: int) -> list[tuple[int, tuple[str, ...]]]:
    if batch_size <= 0:
        raise ValueError("batch_size must be positive")
    if any(not message.strip() for message in messages):
        raise ValueError("messages must not be blank")

    batches: list[tuple[int, tuple[str, ...]]] = []
    for start in range(0, len(messages), batch_size):
        batch_id = len(batches) + 1
        batches.append((batch_id, tuple(messages[start : start + batch_size])))
    return batches


def get_executor_class() -> tuple[type[ThreadPoolExecutor], str]:
    try:
        from concurrent.futures import InterpreterPoolExecutor
    except ImportError:
        return ThreadPoolExecutor, "ThreadPoolExecutor fallback"
    return InterpreterPoolExecutor, "InterpreterPoolExecutor"


def run_workers(messages: list[str], batch_size: int, workers: int) -> tuple[str, list[BatchResult]]:
    if workers < 1:
        raise ValueError("workers must be at least 1")
    batches = build_batches(messages, batch_size)
    if not batches:
        return "no executor needed", []

    executor_class, executor_name = get_executor_class()
    with executor_class(max_workers=workers) as executor:
        raw_results = list(executor.map(analyze_batch, batches))
    results = [build_batch_result(raw) for raw in raw_results]
    return executor_name, sorted(results, key=lambda result: result.batch_id)


def build_report(executor_name: str, results: list[BatchResult]) -> dict[str, Any]:
    return {
        "executor": executor_name,
        "summary": {
            "batches": len(results),
            "messages": sum(result.messages for result in results),
            "words": sum(result.words for result in results),
            "refund_mentions": sum(result.refund_mentions for result in results),
            "urgent_mentions": sum(result.urgent_mentions for result in results),
        },
        "batches": [asdict(result) for result in results],
        "privacy_note": "Report stores counts and digests for fictional messages, not raw private text.",
        "performance_note": "Benchmark against sequential and process versions before making speed claims.",
    }


def safe_generated_output(path: Path) -> Path:
    resolved = path.resolve()
    generated_root = Path("generated").resolve()
    if generated_root != resolved and generated_root not in resolved.parents:
        raise ValueError("output path must stay under generated/")
    return resolved


def write_report(path: Path, report: dict[str, Any]) -> None:
    output_path = safe_generated_output(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")


def demo_messages() -> list[str]:
    return [
        "Customer asks for refund status after duplicate charge.",
        "Urgent support note: export job failed during invoice review.",
        "Billing team needs refund count for weekly quality check.",
        "Customer asks whether the urgent password reset email was sent.",
        "Support lead reviews message categories before handoff.",
        "Refund policy question arrived with missing account details.",
        "Urgent queue audit checks duplicate phrases and risky delays.",
        "Agent writes a careful summary without private notes.",
    ]


def run_app(args: argparse.Namespace) -> Path:
    executor_name, results = run_workers(demo_messages(), args.batch_size, args.workers)
    report = build_report(executor_name, results)
    output = Path(args.output)
    write_report(output, report)
    return output


class CapstoneTests(unittest.TestCase):
    def test_normalize_words_removes_punctuation(self) -> None:
        self.assertEqual(normalize_words("Refund, urgent!"), ["refund", "urgent"])

    def test_build_batches_rejects_blank_messages(self) -> None:
        with self.assertRaises(ValueError):
            build_batches(["ok", "  "], batch_size=2)

    def test_analyze_batch_counts_keywords(self) -> None:
        result = build_batch_result(analyze_batch((1, ("Refund needed now", "urgent refund review"))))
        self.assertEqual(result.messages, 2)
        self.assertEqual(result.refund_mentions, 2)
        self.assertEqual(result.urgent_mentions, 1)

    def test_report_does_not_include_raw_messages(self) -> None:
        result = BatchResult(1, 1, 3, 1, 0, "abc123")
        report = build_report("test executor", [result])
        encoded = json.dumps(report)
        self.assertIn("privacy_note", report)
        self.assertNotIn("Refund needed now", encoded)

    def test_safe_generated_output_rejects_other_folders(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            outside = Path(folder) / "report.json"
            with self.assertRaises(ValueError):
                safe_generated_output(outside)

    def test_run_workers_processes_all_messages(self) -> None:
        executor_name, results = run_workers(demo_messages(), batch_size=3, workers=1)
        self.assertTrue(executor_name)
        self.assertEqual(sum(result.messages for result in results), len(demo_messages()))

    def test_app_writes_report_under_generated(self) -> None:
        output = Path("generated/month08-isolated-workers/test-report.json")
        if output.exists():
            output.unlink()
        written = run_app(argparse.Namespace(output=output, batch_size=3, workers=1))
        report = json.loads(written.read_text(encoding="utf-8"))
        self.assertEqual(report["summary"]["messages"], len(demo_messages()))
        self.assertIn("performance_note", report)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a local isolated-worker experiment.")
    parser.add_argument("--output", default="generated/month08-isolated-workers/report.json")
    parser.add_argument("--batch-size", type=int, default=3)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--test", action="store_true", help="run deterministic capstone tests")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.test:
        program = unittest.main(argv=["capstone-tests"], exit=False)
        if not program.result.wasSuccessful():
            raise SystemExit(1)
        return

    output = run_app(args)
    print(f"Wrote isolated-worker report to {output}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Using live customer messages instead of fictional fixtures.
- Writing raw message text into the final report.
- Returning custom worker objects that cannot cross interpreter boundaries.
- Letting each worker write the same report file.
- Treating the thread fallback as proof of subinterpreter behavior.
- Making speed claims without comparing realistic sequential, process, and interpreter runs.

## 💡 Reminder

The first success condition is not speed. The first success condition is a clean, testable boundary.

## 🧼 Clean-Code Lens

- Keep message normalization separate from batch analysis.
- Keep executor selection separate from worker logic.
- Convert plain worker tuples into dataclasses in the parent.
- Keep report writing in the parent.
- Validate output paths before writing files.
- Use deterministic tests instead of timing-sensitive tests.

## 🧪 Practice Tasks

1. Add a new keyword counter for `password` and update the report summary.
2. Add a command-line option that changes the digest rounds while validating a safe range.
3. Add a test proving raw message text is not written to the report.
4. Create a sequential version and compare its output to the worker version.
5. Write a short benchmark plan without claiming which version will win.

## ✅ Knowledge Check

1. Why does the capstone use fictional messages?
2. Why does `write_report()` run in the parent instead of inside each worker?
3. What does the executor fallback allow, and what does it not prove?
4. Why does the report include a performance note?
5. Why is path validation part of a concurrency capstone?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: privacy, parent-owned output, plain tuple boundary, compatibility fallback, benchmark honesty, safe file boundary
  WATCH: no live data and no speed claims from one run
END

PRACTICE
BEGIN
  EXTEND: keyword counters, digest-round validation, sequential reference
  VERIFY: no raw text in report, tests pass, output remains under generated
  DOCUMENT: benchmark plan and limitations
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `InterpreterPoolExecutor`](https://docs.python.org/3.14/library/concurrent.futures.html#interpreterpoolexecutor)
- [Official Python 3.14 documentation: `concurrent.interpreters`](https://docs.python.org/3.14/library/concurrent.interpreters.html)
- [Official Python 3.14 documentation: `pickle` security warning](https://docs.python.org/3.14/library/pickle.html)
- [Official Python 3.14 documentation: `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: `unittest`](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Isolated-worker projects should start with shareable data boundaries, not speed claims.
- `InterpreterPoolExecutor` is useful when worker functions and messages fit its constraints.
- Fallbacks keep lessons runnable but must be labeled honestly.
- Privacy-safe reports and deterministic tests are part of professional concurrency work.
