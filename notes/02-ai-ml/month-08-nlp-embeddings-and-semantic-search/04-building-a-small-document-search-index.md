# Building A Small Document Search Index

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a search index stores.
- Build a small reusable document search index in Python.
- Validate queries before ranking results.
- Return safe result objects instead of raw internal state.
- Describe filesystem and metadata risks in document indexing.

## 🧠 Layman Explanation

A search index is like a prepared shelf map. Instead of rereading every document from scratch with messy rules each time, the system prepares document vectors once and then compares queries against those vectors.

The index should know exactly which documents it includes. It should not wander through folders, follow surprise paths, or expose every byte of a document just because a query matched it.

> Key mental model: an index is prepared evidence for search, not permission to expose everything it contains.

## 🌍 Why This Matters

Internal search tools are common portfolio and workplace projects. They can search support articles, onboarding docs, release notes, incident runbooks, or policy pages. The difference between a toy and a professional baseline is boundary control: approved input paths, validated metadata, safe snippets, and predictable result shape.

Search is also a performance topic. Precomputing document vectors avoids repeated fitting work for every query.

## 📚 Concept Walkthrough

| Component | Responsibility | Professional Concern |
|---|---|---|
| Loader | Receives approved document records | Do not scan arbitrary folders |
| Vectorizer | Learns vocabulary from documents | Fit once on the corpus |
| Matrix | Stores document vectors | Keep aligned with metadata order |
| Search method | Transforms query and ranks documents | Validate empty and unknown queries |
| Result object | Presents title, score, snippet | Avoid leaking full sensitive text |

The matrix row order matters. If row `2` belongs to document `kb-003`, your metadata list must preserve that same order.

## 💻 Code Example

```python
from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


@dataclass(frozen=True)
class SearchDocument:
    document_id: str
    title: str
    body: str


@dataclass(frozen=True)
class SearchResult:
    document_id: str
    title: str
    score: float
    snippet: str


class DocumentSearchIndex:
    def __init__(self, documents: list[SearchDocument]) -> None:
        if not documents:
            raise ValueError("At least one document is required.")
        self._documents = documents
        self._vectorizer = TfidfVectorizer(lowercase=True, stop_words="english")
        self._document_vectors = self._vectorizer.fit_transform(
            [document.body for document in documents]
        )

    def search(self, query: str, *, limit: int = 3) -> list[SearchResult]:
        cleaned_query = query.strip()
        if not cleaned_query:
            raise ValueError("Search query cannot be empty.")
        if limit < 1:
            raise ValueError("Result limit must be at least 1.")

        query_vector = self._vectorizer.transform([cleaned_query])
        scores = cosine_similarity(query_vector, self._document_vectors).ravel()
        ranked_indexes = scores.argsort()[::-1][:limit]

        results = []
        for index in ranked_indexes:
            document = self._documents[index]
            results.append(
                SearchResult(
                    document_id=document.document_id,
                    title=document.title,
                    score=float(scores[index]),
                    snippet=document.body[:90],
                )
            )
        return results


index = DocumentSearchIndex(
    [
        SearchDocument("kb-001", "Password reset", "Reset passwords from account recovery."),
        SearchDocument("kb-002", "Billing email", "Update invoice emails after checks."),
        SearchDocument("kb-003", "Account lockout", "Unlock accounts after failed login attempts."),
    ]
)

for result in index.search("failed sign in", limit=2):
    print(f"{result.score:.3f} {result.title}: {result.snippet}")
```

This class is intentionally small. It keeps fitting, query transformation, scoring, and result creation in one readable place while hiding internal vectors from callers.

## ⚠️ Common Mistakes

- Refitting the vectorizer every time a user searches.
- Returning full raw document bodies when a short snippet is enough.
- Letting a query choose filesystem paths or index locations.
- Forgetting to validate `limit`.
- Losing alignment between document vectors and document metadata.

## 💡 Reminder

The search index should be boring and predictable: approved documents in, validated query in, safe result objects out.

## 🧼 Clean-Code Lens

- Use dataclasses for documents and results.
- Keep constructor validation strict.
- Keep the public search method small and explicit.
- Use keyword-only arguments for optional controls such as `limit`.
- Avoid exposing vectorizer internals unless a debugging method needs them.

## 🧪 Practice Tasks

1. Add a validation function that rejects duplicate document IDs.
2. Replace the snippet rule with a helper function named `make_snippet`.
3. Add a minimum score threshold so weak matches can be hidden.
4. Write one test case for an empty query.
5. Explain why a user query should never become a file path.

## ✅ Knowledge Check

1. What does a search index store?
2. Why should the vectorizer be fitted once on the document corpus?
3. What can happen if metadata order and matrix rows become misaligned?
4. Why should search results use a result object?
5. What security risk appears when user input controls file paths?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: set of IDs, duplicate check, ValueError
END

TASK 2
BEGIN
  CONSIDER: function body, max length, no raw logging
END

TASK 3
BEGIN
  CONSIDER: score comparison, filtered results, honest empty list
END

TASK 4
BEGIN
  CONSIDER: ValueError, message, no vectorizer call needed
END

TASK 5
BEGIN
  CONSIDER: path traversal, arbitrary reads, approved corpus only
END
```

## 🔗 Resources

- [Python 3.14 documentation: Classes](https://docs.python.org/3.14/tutorial/classes.html)
- [Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [scikit-learn documentation: `TfidfVectorizer`](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html)
- [scikit-learn documentation: `cosine_similarity`](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html)

## 🧭 Takeaways

- A search index prepares document vectors before queries arrive.
- Metadata order must stay aligned with vector rows.
- Search result objects help keep output controlled and testable.
- User input must not control filesystem reads or index boundaries.
