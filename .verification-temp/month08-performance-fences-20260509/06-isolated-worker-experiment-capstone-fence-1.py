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