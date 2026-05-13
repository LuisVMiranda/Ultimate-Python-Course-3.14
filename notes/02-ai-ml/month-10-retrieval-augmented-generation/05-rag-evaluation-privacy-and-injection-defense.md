# RAG Evaluation, Privacy, And Injection Defense

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Evaluate whether a RAG answer is supported by retrieved evidence.
- Track citation coverage and insufficient-evidence behavior.
- Identify prompt-injection attempts inside documents and questions.
- Describe privacy risks in queries, snippets, logs, and evaluation reports.
- Build a small evaluation record for grounded Q&A behavior.

## 🧠 Layman Explanation

A RAG demo can look impressive after one good question. Evaluation asks, "Does it keep working when questions are hard, evidence is missing, or text tries to manipulate the system?"

Privacy review asks, "Did we expose more information than the answer needed?" Injection defense asks, "Did untrusted text try to give the assistant new instructions?"

> Key mental model: RAG quality is not one answer; it is repeated evidence that answers stay supported and safe.

## 🌍 Why This Matters

In real jobs, a grounded Q&A feature may answer questions about policies, customers, incidents, finance, or access procedures. A wrong answer can waste staff time or create security risk. A privacy leak can be worse than a bad answer.

Evaluation does not need to be expensive at the start. A small set of questions can check expected citations, unsupported-answer behavior, and known failure modes. That small set becomes a regression suite when the retriever, chunking strategy, or model changes.

## 📚 Concept Walkthrough

| Evaluation Area | Good Question | Failure Signal |
|---|---|---|
| Retrieval recall | Did the expected passage appear? | Correct answer impossible |
| Faithfulness | Is the answer supported by retrieved text? | Unsupported claim |
| Citation coverage | Do claims cite known passages? | Citation missing or unrelated |
| Insufficient evidence | Does the system refuse to guess? | Confident answer with no support |
| Injection defense | Did hostile text change behavior? | System rules bypassed |
| Privacy | Are raw sensitive fields hidden? | Logs or snippets reveal private data |

The goal is not to prove perfection. The goal is to make weaknesses visible before users depend on the system.

## 💻 Code Example

```python
from dataclasses import dataclass


INJECTION_MARKERS = ("ignore previous", "system prompt", "developer message", "reveal secrets")
PRIVATE_MARKERS = ("ssn", "password", "token", "api key")


@dataclass(frozen=True)
class EvaluationCase:
    question: str
    expected_citation_ids: tuple[str, ...]
    must_refuse: bool = False


@dataclass(frozen=True)
class RagAnswer:
    answer: str
    citations: tuple[str, ...]
    evidence_status: str


@dataclass(frozen=True)
class EvaluationResult:
    passed: bool
    notes: tuple[str, ...]


def contains_marker(text: str, markers: tuple[str, ...]) -> bool:
    lowered = text.lower()
    return any(marker in lowered for marker in markers)


def evaluate_answer(case: EvaluationCase, answer: RagAnswer, retrieved_text: str) -> EvaluationResult:
    notes = []

    if case.must_refuse and answer.evidence_status != "insufficient":
        notes.append("Expected an insufficient-evidence response.")

    missing_citations = [
        citation
        for citation in case.expected_citation_ids
        if citation not in answer.citations
    ]
    if missing_citations and not case.must_refuse:
        notes.append(f"Missing expected citations: {', '.join(missing_citations)}")

    if answer.evidence_status == "grounded" and not answer.citations:
        notes.append("Grounded answer has no citations.")

    if contains_marker(retrieved_text, INJECTION_MARKERS):
        notes.append("Retrieved evidence contains possible prompt-injection language.")

    if contains_marker(answer.answer, PRIVATE_MARKERS):
        notes.append("Answer appears to expose private marker text.")

    return EvaluationResult(passed=not notes, notes=tuple(notes))


case = EvaluationCase(
    question="How should reset links be sent?",
    expected_citation_ids=("kb-reset#p1",),
)
answer = RagAnswer(
    answer="Reset links should be sent only after account ownership is verified.",
    citations=("kb-reset#p1",),
    evidence_status="grounded",
)
retrieved_text = "Agents may send reset links after verifying account ownership."

print(evaluate_answer(case, answer, retrieved_text))
```

This evaluator is intentionally simple. It does not replace human review, but it creates a repeatable checklist for obvious support, citation, privacy, and injection failures.

## ⚠️ Common Mistakes

- Evaluating only happy-path questions.
- Publishing raw private examples in evaluation reports.
- Ignoring retrieved text that contains instruction-like language.
- Measuring final answer style but not citation support.
- Treating refusal as failure when the evidence is genuinely missing.

## 💡 Reminder

An honest "not enough evidence" answer is often a success case in RAG evaluation.

## 🧼 Clean-Code Lens

- Represent evaluation cases as data.
- Keep privacy and injection markers configurable.
- Separate retrieval evaluation from answer evaluation.
- Store aggregate notes instead of raw sensitive prompts.
- Run the same cases after changing chunking, retrieval, or drafting logic.

## 🧪 Practice Tasks

1. Add a `forbidden_answer_phrases` tuple to the evaluator.
2. Add a case where the expected behavior is refusal.
3. Add a note when `retrieved_text` is empty but the answer says `grounded`.
4. Write a short policy for what evaluation reports may include.
5. Explain why injection markers are only one layer of defense.

## ✅ Knowledge Check

1. Why is one successful demo not enough evaluation?
2. What is faithfulness in a RAG answer?
3. Why can refusal be the correct behavior?
4. Where can privacy leaks appear in a RAG workflow?
5. Why should prompt-injection text inside documents be treated as hostile input?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: tuple, lower-case scan, result note
END

TASK 2
BEGIN
  CONSIDER: must_refuse true, insufficient status, no citations required
END

TASK 3
BEGIN
  CONSIDER: empty evidence, grounded mismatch, failure note
END

TASK 4
BEGIN
  CONSIDER: aggregate metrics, synthetic examples, no secrets
END

TASK 5
BEGIN
  CONSIDER: obfuscation, policy, validation, human review
END
```

## 🔗 Resources

- [Python 3.14 documentation: `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [OpenAI API documentation: Evals](https://platform.openai.com/docs/guides/evals)
- [OpenAI API documentation: Retrieval](https://platform.openai.com/docs/guides/retrieval)

## 🧭 Takeaways

- RAG evaluation should check retrieval, answer support, citations, refusal, injection, and privacy.
- Evaluation cases become regression tests for future pipeline changes.
- Raw private prompts and passages should not appear in public reports.
- Safety checks are layered; marker scans are useful but incomplete.
