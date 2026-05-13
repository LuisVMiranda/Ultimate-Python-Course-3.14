# Preparing Documents, Chunks, And Metadata

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why RAG systems split documents into chunks.
- Create stable passage IDs from approved document records.
- Preserve useful metadata without exposing private fields.
- Validate chunk size, source type, and document ownership.
- Describe how poor chunking damages retrieval quality.

## 🧠 Layman Explanation

Searching an entire long document is like asking someone to quote a whole manual when you only need one paragraph. Chunking breaks the manual into smaller labeled passages so the retrieval step can find the right area.

Good chunks are large enough to contain useful meaning and small enough to avoid dragging unrelated material into the answer.

> Key mental model: a chunk is a searchable evidence card with its own ID, source, and boundary.

## 🌍 Why This Matters

Workplace RAG projects often fail before the model is involved. If documents are loaded from messy folders, split in random places, or stripped of source metadata, the answer layer cannot cite evidence honestly. A clean corpus also makes debugging easier: you can ask, "Was the right passage even available?"

Document preparation is also a security boundary. Internal policies, support notes, and onboarding documents may contain private names, account references, or operational instructions. A portfolio project should use synthetic or approved material and keep source metadata minimal.

## 📚 Concept Walkthrough

| Preparation Choice | Good Baseline | Risky Shortcut |
|---|---|---|
| Document source | Approved in-code records or reviewed files | Recursive folder scan from user input |
| Chunk size | Small paragraph groups with overlap when needed | One huge document blob |
| Chunk ID | Stable document ID plus passage number | Random ID that changes each run |
| Metadata | Title, audience, freshness, source type | Private author notes or raw paths |
| Cleaning | Normalize whitespace and remove control text | Delete meaning-bearing words blindly |

Chunking strategy depends on the documents. Support articles may work well as short sections. Legal or safety policies may need exact section boundaries and careful review.

## 💻 Code Example

```python
from dataclasses import dataclass
import re


ALLOWED_SOURCE_TYPES = {"support_article", "runbook", "policy"}


@dataclass(frozen=True)
class SourceDocument:
    document_id: str
    title: str
    source_type: str
    body: str


@dataclass(frozen=True)
class Passage:
    passage_id: str
    document_id: str
    title: str
    source_type: str
    text: str


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def validate_document(document: SourceDocument) -> None:
    if not document.document_id.strip():
        raise ValueError("Document ID is required.")
    if document.source_type not in ALLOWED_SOURCE_TYPES:
        raise ValueError("Unsupported source type.")
    if len(normalize_text(document.body)) < 40:
        raise ValueError("Document body is too short to index usefully.")


def chunk_document(document: SourceDocument, *, words_per_chunk: int = 45) -> list[Passage]:
    validate_document(document)
    if words_per_chunk < 20:
        raise ValueError("Chunk size is too small for useful context.")

    words = normalize_text(document.body).split()
    passages = []
    for start in range(0, len(words), words_per_chunk):
        chunk_words = words[start : start + words_per_chunk]
        if len(chunk_words) < 12:
            continue
        passage_number = len(passages) + 1
        passages.append(
            Passage(
                passage_id=f"{document.document_id}#p{passage_number}",
                document_id=document.document_id,
                title=document.title.strip(),
                source_type=document.source_type,
                text=" ".join(chunk_words),
            )
        )
    return passages


document = SourceDocument(
    document_id="kb-reset",
    title="Password Reset Policy",
    source_type="support_article",
    body=(
        "Support agents may send password reset links after verifying account ownership. "
        "Agents must not ask customers to share passwords. Reset links expire after a short "
        "period and should be sent only to the verified account email."
    ),
)

for passage in chunk_document(document, words_per_chunk=24):
    print(passage.passage_id, passage.text)
```

This example keeps document input explicit. It does not walk a filesystem, accept arbitrary paths, or store private path metadata in the passage.

## ⚠️ Common Mistakes

- Splitting documents without stable passage IDs.
- Indexing private raw file paths as citation metadata.
- Creating chunks so tiny that each one loses meaning.
- Creating chunks so large that irrelevant text pollutes answers.
- Removing safety warnings during text cleaning.

## 💡 Reminder

If the corpus is messy, the generated answer will inherit that mess and make it harder to debug.

## 🧼 Clean-Code Lens

- Separate document validation from chunk creation.
- Keep allowlists for source types and audiences.
- Use deterministic passage IDs.
- Keep chunking parameters explicit and testable.
- Preserve source titles while avoiding private operational metadata.

## 🧪 Practice Tasks

1. Add an `audience` field and allow only `public`, `internal`, or `restricted`.
2. Reject duplicate document IDs before chunking a collection.
3. Add a `max_words_per_chunk` guard.
4. Explain when paragraph-based chunking may be better than fixed word counts.
5. Write a short privacy note for a corpus built from support articles.

## ✅ Knowledge Check

1. Why do RAG systems split documents into chunks?
2. What makes a passage ID stable?
3. Why can source metadata leak private information?
4. What happens when chunks are too large?
5. Why should document preparation be tested before generation?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dataclass field, allowlist, validation branch
END

TASK 2
BEGIN
  CONSIDER: set, duplicate ID, collection-level check
END

TASK 3
BEGIN
  CONSIDER: lower bound, upper bound, ValueError
END

TASK 4
BEGIN
  CONSIDER: headings, natural sections, preserve meaning
END

TASK 5
BEGIN
  CONSIDER: synthetic data, no customer identifiers, approved sources
END
```

## 🔗 Resources

- [Python 3.14 documentation: `re`](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [OpenAI API documentation: Retrieval](https://platform.openai.com/docs/guides/retrieval)
- [scikit-learn documentation: Working with text data](https://scikit-learn.org/stable/tutorial/text_analytics/working_with_text_data.html)

## 🧭 Takeaways

- Document preparation is part of RAG quality, not a clerical step.
- Chunks need stable IDs, meaningful text, and safe metadata.
- User input should not choose arbitrary files for indexing.
- A clean corpus makes retrieval and answer evaluation easier.
