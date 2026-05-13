# Grounded Q&A Prototype Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Assemble a small end-to-end grounded Q&A prototype.
- Keep document records, retrieval, drafting, validation, and evaluation separate.
- Return answers with citation IDs and evidence status.
- Add a lightweight regression test for a RAG workflow.
- Present a portfolio project with honest safety and quality limits.

## 🧠 Layman Explanation

The capstone is a tiny version of the full RAG workflow. You give the system approved support articles, ask a question, retrieve likely evidence, draft an answer, validate the citations, and check whether the result is good enough to show.

The important professional skill is not making the prototype look magical. It is making the prototype explainable, testable, and honest about what it can and cannot answer.

> Key mental model: a portfolio RAG project should show controlled evidence, visible citations, and measured limits.

## 🌍 Why This Matters

Grounded Q&A assistants are common AI application projects. Employers will care less about a flashy demo than whether you understand source boundaries, prompt injection, evaluation, privacy, and failure handling.

This capstone stays local and deterministic. It uses TF-IDF retrieval and a fake answer drafter so learners can run and test the architecture without API keys. Later, the fake drafter can be replaced with a real model client while keeping the same validation and evaluation contracts.

## 📚 Concept Walkthrough

| Module Boundary | Responsibility | Capstone Evidence |
|---|---|---|
| Corpus setup | Defines approved documents | No arbitrary filesystem reads |
| Retriever | Finds relevant passages | Top results and scores are inspectable |
| Drafter | Creates answer-shaped data | Fake client keeps tests deterministic |
| Validator | Checks citations and status | Unknown citations are rejected |
| Evaluator | Records support and safety notes | Weak evidence is visible |
| README/report | Explains limits | Portfolio claims stay honest |

The capstone can be small. The quality comes from clear boundaries and documented behavior.

## 💻 Code Example

```python
import json
from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


@dataclass(frozen=True)
class Passage:
    passage_id: str
    title: str
    text: str


@dataclass(frozen=True)
class CitationCandidate:
    passage_id: str
    title: str
    text: str
    score: float


@dataclass(frozen=True)
class GroundedAnswer:
    answer: str
    citations: tuple[str, ...]
    evidence_status: str


class Retriever:
    def __init__(self, passages: list[Passage]) -> None:
        if not passages:
            raise ValueError("At least one passage is required.")
        self._passages = passages
        self._vectorizer = TfidfVectorizer(lowercase=True, stop_words="english")
        self._vectors = self._vectorizer.fit_transform([passage.text for passage in passages])

    def retrieve(self, question: str, *, minimum_score: float = 0.05) -> list[CitationCandidate]:
        cleaned_question = question.strip()
        if not cleaned_question:
            raise ValueError("Question cannot be empty.")

        scores = cosine_similarity(
            self._vectorizer.transform([cleaned_question]),
            self._vectors,
        ).ravel()
        ranked_indexes = scores.argsort()[::-1]

        candidates = []
        for index in ranked_indexes[:3]:
            score = float(scores[index])
            if score >= minimum_score:
                passage = self._passages[index]
                candidates.append(
                    CitationCandidate(
                        passage_id=passage.passage_id,
                        title=passage.title,
                        text=passage.text,
                        score=score,
                    )
                )
        return candidates


def fake_draft_answer(question: str, candidates: list[CitationCandidate]) -> str:
    if not candidates:
        return json.dumps(
            {
                "answer": "The retrieved evidence is insufficient to answer this question.",
                "citations": [],
                "evidence_status": "insufficient",
            }
        )

    best = candidates[0]
    answer = f"According to {best.title}, {best.text}"
    return json.dumps(
        {
            "answer": answer,
            "citations": [best.passage_id],
            "evidence_status": "grounded",
        }
    )


def validate_answer(raw_answer: str, candidates: list[CitationCandidate]) -> GroundedAnswer:
    data = json.loads(raw_answer)
    if not isinstance(data, dict):
        raise ValueError("Answer must be a JSON object.")

    answer = data.get("answer")
    citations = data.get("citations")
    evidence_status = data.get("evidence_status")
    allowed_ids = {candidate.passage_id for candidate in candidates}

    if not isinstance(answer, str) or len(answer.strip()) < 20:
        raise ValueError("Answer text is too short.")
    if not isinstance(citations, list) or not all(isinstance(item, str) for item in citations):
        raise ValueError("Citations must be a list of strings.")
    if any(citation not in allowed_ids for citation in citations):
        raise ValueError("Answer cited evidence that was not retrieved.")
    if evidence_status not in {"grounded", "insufficient"}:
        raise ValueError("Unsupported evidence status.")
    if evidence_status == "grounded" and not citations:
        raise ValueError("Grounded answers require citations.")

    return GroundedAnswer(
        answer=answer.strip(),
        citations=tuple(citations),
        evidence_status=evidence_status,
    )


def answer_question(question: str, retriever: Retriever) -> GroundedAnswer:
    candidates = retriever.retrieve(question)
    raw_answer = fake_draft_answer(question, candidates)
    return validate_answer(raw_answer, candidates)


passages = [
    Passage(
        "kb-reset#p1",
        "Password Reset Policy",
        "Agents may send password reset links after verifying account ownership.",
    ),
    Passage(
        "kb-billing#p1",
        "Billing Email Policy",
        "Billing email updates require a confirmed account email and audit note.",
    ),
    Passage(
        "kb-lockout#p1",
        "Account Lockout Runbook",
        "Failed login attempts may lock an account until verification is complete.",
    ),
]

retriever = Retriever(passages)
result = answer_question("What should agents do for password reset requests?", retriever)
print(result)
```

This is a learning prototype, not a production architecture. It has the right seams for future growth: a real model client can replace `fake_draft_answer`, and stronger retrieval can replace TF-IDF without removing validation.

## ⚠️ Common Mistakes

- Building the whole capstone in one long function.
- Showing generated answers without citation IDs.
- Claiming the prototype knows answers outside the approved corpus.
- Skipping the insufficient-evidence path.
- Publishing private internal documents as portfolio data.

## 💡 Reminder

Your portfolio writeup should be honest: "This prototype demonstrates grounded Q&A architecture, local retrieval, citation validation, and safety evaluation."

## 🧼 Clean-Code Lens

- Keep corpus records small and synthetic.
- Keep retrieval, drafting, validation, and orchestration separate.
- Use deterministic fake outputs for tests.
- Prefer explicit evidence status over hidden confidence claims.
- Document what would need to change for production use.

## 🧪 Practice Tasks

1. Add a `run_evaluation_cases` function with three questions.
2. Add a question that should return insufficient evidence.
3. Add a `source_type` field and refuse `restricted` passages for public answers.
4. Write a portfolio README section named `Known Limits`.
5. Explain which function you would replace first when connecting a real LLM API.

## ✅ Knowledge Check

1. Why does the capstone use a fake drafter?
2. What makes the answer validation layer reusable?
3. Why should insufficient evidence be part of the normal workflow?
4. What should citations point to?
5. What should a professional portfolio claim avoid saying about this prototype?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: list of cases, expected citations, aggregate notes
END

TASK 2
BEGIN
  CONSIDER: unrelated question, empty candidates, insufficient status
END

TASK 3
BEGIN
  CONSIDER: metadata field, audience policy, filtering before drafting
END

TASK 4
BEGIN
  CONSIDER: synthetic data, local retrieval, no production guarantee
END

TASK 5
BEGIN
  CONSIDER: fake_draft_answer, client interface, validation unchanged
END
```

## 🔗 Resources

- [Python 3.14 documentation: `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 documentation: `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [scikit-learn documentation: `TfidfVectorizer`](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html)
- [OpenAI API documentation: Retrieval](https://platform.openai.com/docs/guides/retrieval)
- [OpenAI API documentation: Structured Outputs](https://platform.openai.com/docs/guides/structured-outputs?api-mode=responses)

## 🧭 Takeaways

- A credible RAG capstone is small, cited, testable, and honest.
- Retrieval and generation should stay behind replaceable boundaries.
- Validation should survive when the fake client becomes a real model client.
- Portfolio claims should emphasize architecture and evaluation, not magical certainty.
