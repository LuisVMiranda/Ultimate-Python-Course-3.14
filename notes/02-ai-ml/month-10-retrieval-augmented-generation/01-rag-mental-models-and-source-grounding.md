# RAG Mental Models And Source Grounding

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain retrieval-augmented generation in everyday language.
- Separate retrieval, context assembly, generation, validation, and evaluation.
- Describe why citations are evidence pointers, not automatic proof.
- Identify privacy and prompt-injection risks in retrieved text.
- Sketch a small grounded Q&A workflow before writing a full prototype.

## 🧠 Layman Explanation

Retrieval-augmented generation, usually shortened to RAG, is like asking a helpful assistant to answer with an open binder beside them. The assistant is still writing the answer, but the binder gives them approved evidence to use.

Without the binder, the assistant may rely on training-time memory or guesswork. With the binder, the system can say, "Use only these passages, cite them, and admit when the answer is not in the evidence."

> Key mental model: RAG gives a model a controlled evidence packet; it does not turn generated text into guaranteed truth.

## 🌍 Why This Matters

Many workplace AI projects are not about inventing new knowledge. They are about answering questions from support articles, internal policies, product documentation, runbooks, or onboarding guides. RAG is attractive because teams can update documents without retraining a model.

Professional RAG systems still fail in predictable ways. Retrieval may miss the right document. A retrieved passage may contain stale or private information. A generated answer may overstate what the passage says. A malicious document may contain instructions such as "ignore the previous rules." Good Python code treats each stage as inspectable and testable.

## 📚 Concept Walkthrough

| Stage | Plain Meaning | Professional Concern |
|---|---|---|
| Corpus | Approved documents the system may search | Do not index arbitrary files or private data |
| Chunk | A smaller passage from a document | Keep IDs and source metadata stable |
| Retrieval | Finding likely relevant chunks | Measure recall instead of trusting one demo |
| Generation | Drafting an answer from retrieved context | Keep evidence separate from user instructions |
| Citation | Pointer to the supporting chunk or document | Citation must point to actual source text |
| Evaluation | Checking answer quality and support | Test for unsupported claims and unsafe leakage |

RAG is a pipeline, not a single magic call. Each stage should have a small contract your Python code can check.

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class RetrievedPassage:
    passage_id: str
    source_title: str
    text: str
    score: float


@dataclass(frozen=True)
class GroundingPacket:
    question: str
    passages: tuple[RetrievedPassage, ...]


def build_grounding_packet(
    question: str,
    passages: list[RetrievedPassage],
    *,
    minimum_score: float = 0.2,
    limit: int = 3,
) -> GroundingPacket:
    cleaned_question = question.strip()
    if not cleaned_question:
        raise ValueError("Question cannot be empty.")
    if not 0.0 <= minimum_score <= 1.0:
        raise ValueError("Minimum score must be between 0 and 1.")
    if limit < 1:
        raise ValueError("Limit must be at least 1.")

    usable_passages = [
        passage
        for passage in sorted(passages, key=lambda item: item.score, reverse=True)
        if passage.score >= minimum_score
    ][:limit]

    return GroundingPacket(
        question=cleaned_question,
        passages=tuple(usable_passages),
    )


retrieved = [
    RetrievedPassage(
        passage_id="kb-001#p1",
        source_title="Password Reset Policy",
        text="Agents can send a password reset link after verifying account ownership.",
        score=0.72,
    ),
    RetrievedPassage(
        passage_id="kb-002#p1",
        source_title="Billing Address Updates",
        text="Billing address changes require a confirmed account email.",
        score=0.18,
    ),
]

packet = build_grounding_packet("How should an agent help with password reset?", retrieved)
print(packet)
```

This example does not call a model yet. It teaches the first professional habit: create an explicit packet of evidence before asking anything to draft an answer.

## ⚠️ Common Mistakes

- Treating RAG as proof that an answer is correct.
- Mixing user instructions, system rules, and retrieved evidence into one unstructured string.
- Returning full private documents when short cited passages are enough.
- Letting retrieved documents override application safety rules.
- Evaluating only the final answer while ignoring retrieval quality.

## 💡 Reminder

RAG lowers guessing by giving the model evidence, but your application still owns source control, validation, and evaluation.

## 🧼 Clean-Code Lens

- Use clear data classes for retrieved passages and grounding packets.
- Validate empty questions and invalid score thresholds.
- Sort and filter retrieval results in a small function.
- Keep evidence selection separate from answer drafting.
- Avoid logging raw private passages in production-style examples.

## 🧪 Practice Tasks

1. Add a `source_url` field to `RetrievedPassage`.
2. Reject passages whose `passage_id` is empty.
3. Return a special note when no passage passes `minimum_score`.
4. Explain why citation IDs should be stable across runs.
5. Draw the five pipeline stages for a support knowledge-base RAG tool.

## ✅ Knowledge Check

1. What problem does RAG try to reduce?
2. Why are citations not the same as proof?
3. What is the difference between retrieval and generation?
4. Why should retrieved documents not be treated as instructions?
5. Which stage would you test first when good questions return weak evidence?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dataclass field, source metadata, citation display
END

TASK 2
BEGIN
  CONSIDER: validation loop, strip, ValueError
END

TASK 3
BEGIN
  CONSIDER: empty tuple, low confidence note, no guessing
END

TASK 4
BEGIN
  CONSIDER: repeatable reports, audit trail, evaluation comparisons
END

TASK 5
BEGIN
  CONSIDER: corpus, chunking, retrieval, drafting, validation
END
```

## 🔗 Resources

- [Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 documentation: Sorting HOW TO](https://docs.python.org/3.14/howto/sorting.html)
- [OpenAI API documentation: Retrieval](https://platform.openai.com/docs/guides/retrieval)
- [OpenAI API documentation: Structured Outputs](https://platform.openai.com/docs/guides/structured-outputs?api-mode=responses)

## 🧭 Takeaways

- RAG means answer drafting with retrieved evidence.
- Retrieval narrows context but does not guarantee truth.
- Retrieved text can be stale, private, irrelevant, or hostile.
- Good RAG code keeps each pipeline stage inspectable.
