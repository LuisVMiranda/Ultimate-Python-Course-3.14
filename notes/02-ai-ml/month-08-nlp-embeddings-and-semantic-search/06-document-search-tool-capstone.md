# Document Search Tool Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small document search tool from approved text records.
- Separate document loading, indexing, searching, and evaluation.
- Use TF-IDF and cosine similarity for local search.
- Produce a safe portfolio report with limitations.
- Explain how this capstone prepares for later RAG systems.

## 🧠 Layman Explanation

The capstone is a small internal search engine. It does not crawl the internet, read every file on your machine, or answer questions like a chatbot. It receives approved documents, builds a searchable representation, and returns likely matches for a query.

That narrow scope is a strength. Professional AI work often starts with controlled building blocks that can be tested before a larger assistant is trusted.

> Key mental model: a useful AI foundation is often a small, testable retrieval tool with clear limits.

## 🌍 Why This Matters

Many companies need searchable internal knowledge: support procedures, troubleshooting guides, onboarding docs, runbooks, compliance notes, and product FAQs. A document search tool is a realistic portfolio project because it connects Python fundamentals, NLP, privacy, evaluation, and clean architecture.

Later, a retrieval-augmented generation system can use a search tool like this to choose source documents before generating an answer.

## 📚 Concept Walkthrough

| Part | What It Does | Quality Requirement |
|---|---|---|
| Document model | Stores ID, title, access level, body | Validated metadata |
| Loader | Creates approved documents | No arbitrary file reads |
| Index | Fits TF-IDF on document bodies | Reused for all queries |
| Search | Ranks documents for a query | Handles empty and weak matches |
| Evaluation | Tests realistic queries | Records failures and limits |
| Report | Explains results | No private raw text |

The final result should be easy to show in a portfolio: source code, sample synthetic documents, evaluation table, and a short limitations section.

## 💻 Code Example

```python
from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


@dataclass(frozen=True)
class Document:
    document_id: str
    title: str
    access_level: str
    body: str


@dataclass(frozen=True)
class SearchResult:
    document_id: str
    title: str
    score: float
    snippet: str


class KnowledgeBaseSearch:
    def __init__(self, documents: list[Document], *, min_score: float = 0.05) -> None:
        validate_documents(documents)
        self._documents = documents
        self._min_score = min_score
        self._vectorizer = TfidfVectorizer(lowercase=True, stop_words="english")
        self._document_vectors = self._vectorizer.fit_transform(
            [document.body for document in documents]
        )

    def search(self, query: str, *, limit: int = 3) -> list[SearchResult]:
        cleaned_query = query.strip()
        if not cleaned_query:
            raise ValueError("Search query cannot be empty.")
        if limit < 1:
            raise ValueError("Limit must be at least 1.")

        query_vector = self._vectorizer.transform([cleaned_query])
        scores = cosine_similarity(query_vector, self._document_vectors).ravel()
        ranked_indexes = scores.argsort()[::-1]

        results = []
        for index in ranked_indexes:
            score = float(scores[index])
            if score < self._min_score or len(results) >= limit:
                continue
            document = self._documents[index]
            results.append(
                SearchResult(
                    document_id=document.document_id,
                    title=document.title,
                    score=score,
                    snippet=make_snippet(document.body),
                )
            )
        return results


def validate_documents(documents: list[Document]) -> None:
    if not documents:
        raise ValueError("At least one document is required.")

    seen_ids = set()
    for document in documents:
        if document.document_id in seen_ids:
            raise ValueError(f"Duplicate document ID: {document.document_id}")
        if not document.document_id.startswith("kb-"):
            raise ValueError("Only approved knowledge-base IDs are allowed.")
        if document.access_level != "public_internal":
            raise ValueError("Capstone demo can only use public_internal documents.")
        if len(document.body.strip()) < 20:
            raise ValueError("Document body is too short.")
        seen_ids.add(document.document_id)


def make_snippet(text: str, *, max_length: int = 96) -> str:
    compact = " ".join(text.split())
    if len(compact) <= max_length:
        return compact
    return f"{compact[: max_length - 3]}..."


def load_demo_documents() -> list[Document]:
    return [
        Document(
            "kb-001",
            "Password reset",
            "public_internal",
            "Employees reset forgotten passwords from the account recovery page.",
        ),
        Document(
            "kb-002",
            "Billing email updates",
            "public_internal",
            "Support updates invoice email addresses only after identity checks.",
        ),
        Document(
            "kb-003",
            "Account lockout",
            "public_internal",
            "Accounts unlock after failed login attempts are reviewed by support.",
        ),
    ]


search_tool = KnowledgeBaseSearch(load_demo_documents())
for result in search_tool.search("cannot login after many failed attempts", limit=2):
    print(f"{result.score:.3f} {result.document_id} {result.title}")
    print(result.snippet)
```

This is a portfolio-safe foundation. It uses synthetic documents, validates the corpus, rejects non-demo access levels, and shows snippets instead of exposing full internal content.

## ⚠️ Common Mistakes

- Turning the capstone into a chatbot before the search behavior is tested.
- Using real workplace documents without permission.
- Claiming semantic understanding when the implementation is TF-IDF word-overlap search.
- Ignoring weak matches and empty results.
- Publishing evaluation reports that contain private queries or snippets.

## 💡 Reminder

The capstone is successful when it is honest, testable, and bounded. It does not need to pretend to be a production AI assistant.

## 🧼 Clean-Code Lens

- Keep models, validation, indexing, and reporting separate.
- Use synthetic or approved documents only.
- Add tests for duplicate IDs, empty queries, and weak-match behavior.
- Keep the public result shape small and stable.
- Write limitations before future-improvement ideas.

## 🧪 Practice Tasks

1. Add two more synthetic knowledge-base documents.
2. Create five evaluation queries with expected document IDs.
3. Add a function that reports top-1 pass rate.
4. Add a short `README` section describing privacy limits.
5. Compare one failed query against the vocabulary and explain the mismatch.

## ✅ Knowledge Check

1. Why is the capstone limited to approved documents?
2. Why is TF-IDF a good first search baseline?
3. What should happen when every score is below `min_score`?
4. Why should the report include failed queries?
5. How does this tool prepare for retrieval-augmented generation?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: synthetic body text, kb prefix, public_internal access
END

TASK 2
BEGIN
  CONSIDER: realistic query, expected ID, before tuning
END

TASK 3
BEGIN
  CONSIDER: passed count, total cases, division, empty guard
END

TASK 4
BEGIN
  CONSIDER: no real secrets, synthetic docs, snippet policy, query logs
END

TASK 5
BEGIN
  CONSIDER: vocabulary terms, synonym gap, missing words
END
```

## 🔗 Resources

- [Python 3.14 documentation: Classes](https://docs.python.org/3.14/tutorial/classes.html)
- [Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [scikit-learn documentation: `TfidfVectorizer`](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html)
- [scikit-learn documentation: `cosine_similarity`](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html)

## 🧭 Takeaways

- A bounded document search tool is a realistic AI portfolio project.
- TF-IDF search is local, inspectable, and useful as a baseline.
- Privacy, validation, and evaluation are part of the product, not extra paperwork.
- Retrieval quality must be understood before adding LLM-generated answers.
