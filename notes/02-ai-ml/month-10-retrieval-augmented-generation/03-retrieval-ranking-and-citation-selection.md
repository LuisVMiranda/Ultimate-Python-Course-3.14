# Retrieval, Ranking, And Citation Selection

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small passage retriever with TF-IDF and cosine similarity.
- Explain why ranking scores are signals, not truth.
- Return citation-ready passage records.
- Filter weak matches instead of forcing an answer.
- Identify retrieval tests that protect grounded Q&A quality.

## 🧠 Layman Explanation

Retrieval is the part of RAG that asks, "Which evidence cards look most related to this question?" Ranking puts the strongest-looking cards first.

The ranking score is not a judge. It is closer to a sorting hint. A high score can still be wrong, and a low score can hide a useful passage if the question uses different wording.

> Key mental model: retrieval chooses candidate evidence; it does not decide what is true.

## 🌍 Why This Matters

RAG answers can only be as grounded as the evidence they receive. If retrieval misses the policy passage, the answer drafter may guess. If retrieval returns unrelated passages, the answer may cite irrelevant sources.

For this course, we use TF-IDF from scikit-learn because it is inspectable, local, and already introduced in Month 08. Production systems may use dense embeddings, vector databases, hybrid search, rerankers, or managed retrieval services. The professional habits remain the same: validate queries, rank evidence, preserve citations, and evaluate results.

## 📚 Concept Walkthrough

| Retrieval Idea | Meaning | Practical Check |
|---|---|---|
| Query vector | Numeric representation of the question | Empty queries are rejected |
| Passage vector | Numeric representation of indexed passage text | Matrix rows align with passage list |
| Similarity score | How close query and passage look | Apply a minimum score threshold |
| Top-k | Number of results requested | Keep limits small and explicit |
| Citation selection | Choosing source IDs for the answer packet | Return IDs, titles, and snippets |

Retrieval code should make weak evidence visible. An empty result is often safer than an invented answer.

## 💻 Code Example

```python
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
    snippet: str
    score: float


class PassageRetriever:
    def __init__(self, passages: list[Passage]) -> None:
        if not passages:
            raise ValueError("At least one passage is required.")
        self._passages = passages
        self._vectorizer = TfidfVectorizer(lowercase=True, stop_words="english")
        self._passage_vectors = self._vectorizer.fit_transform(
            [passage.text for passage in passages]
        )

    def retrieve(
        self,
        question: str,
        *,
        limit: int = 3,
        minimum_score: float = 0.05,
    ) -> list[CitationCandidate]:
        cleaned_question = question.strip()
        if not cleaned_question:
            raise ValueError("Question cannot be empty.")
        if limit < 1:
            raise ValueError("Limit must be at least 1.")
        if not 0.0 <= minimum_score <= 1.0:
            raise ValueError("Minimum score must be between 0 and 1.")

        query_vector = self._vectorizer.transform([cleaned_question])
        scores = cosine_similarity(query_vector, self._passage_vectors).ravel()
        ranked_indexes = scores.argsort()[::-1]

        candidates = []
        for index in ranked_indexes:
            score = float(scores[index])
            if score < minimum_score:
                continue
            passage = self._passages[index]
            candidates.append(
                CitationCandidate(
                    passage_id=passage.passage_id,
                    title=passage.title,
                    snippet=passage.text[:140],
                    score=score,
                )
            )
            if len(candidates) == limit:
                break
        return candidates


retriever = PassageRetriever(
    [
        Passage("kb-reset#p1", "Password Reset", "Password reset links require ownership verification."),
        Passage("kb-billing#p1", "Billing Email", "Invoice emails can be changed after account checks."),
        Passage("kb-lockout#p1", "Account Lockout", "Failed login attempts may temporarily lock an account."),
    ]
)

for candidate in retriever.retrieve("How do agents handle failed login lockouts?", limit=2):
    print(f"{candidate.score:.3f} {candidate.passage_id}: {candidate.snippet}")
```

This code returns citation candidates, not final answers. The next stage can decide how to assemble these passages into a prompt and how to report missing evidence.

## ⚠️ Common Mistakes

- Treating the highest-ranked passage as automatically correct.
- Returning citation IDs without snippets for human review.
- Ignoring low scores and forcing a generated answer anyway.
- Letting the user set an unbounded `limit`.
- Forgetting retrieval tests for common user questions.

## 💡 Reminder

Retrieval should be honest about weak evidence. A professional system can say, "I do not have enough source support."

## 🧼 Clean-Code Lens

- Keep retriever setup in a class with a narrow public method.
- Validate query text, result limit, and score threshold.
- Return citation candidates as data classes.
- Keep vectorizer internals private.
- Add tests for empty queries, weak matches, and expected top results.

## 🧪 Practice Tasks

1. Add a `max_limit` guard so callers cannot request too many passages.
2. Add a `source_type` field to `CitationCandidate`.
3. Return an empty list when every score is below the threshold.
4. Create three test questions with expected top passage IDs.
5. Explain how dense embeddings could change retrieval behavior.

## ✅ Knowledge Check

1. What does a retrieval score represent?
2. Why should top-k limits stay small and explicit?
3. Why is an empty retrieval result sometimes the correct result?
4. What alignment must be preserved between vectors and metadata?
5. Which test would catch a retriever that ranks billing above password reset for reset questions?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: upper bound, min call, ValueError
END

TASK 2
BEGIN
  CONSIDER: dataclass field, passage metadata, display policy
END

TASK 3
BEGIN
  CONSIDER: threshold comparison, no fallback answer
END

TASK 4
BEGIN
  CONSIDER: question list, expected ID, ranking assertion
END

TASK 5
BEGIN
  CONSIDER: semantic similarity, less exact wording, new failure modes
END
```

## 🔗 Resources

- [Python 3.14 documentation: Classes](https://docs.python.org/3.14/tutorial/classes.html)
- [Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [scikit-learn documentation: `TfidfVectorizer`](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html)
- [scikit-learn documentation: `cosine_similarity`](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html)

## 🧭 Takeaways

- Retrieval selects likely evidence, not final truth.
- Scores need thresholds, tests, and human interpretation.
- Citation candidates should include stable IDs and snippets.
- Weak retrieval should stop generation or force an uncertainty response.
