# Text As Data And Language Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why text is harder for computers than tables of numbers.
- Describe documents, queries, tokens, vocabulary, and corpus boundaries.
- Identify privacy and leakage risks in text collections.
- Prepare a tiny text corpus with safe metadata.
- Explain why search systems need evaluation, not just a demo query.

## 🧠 Layman Explanation

Text search starts with a strange problem: people write meaning, but computers compare symbols. A support article says "reset your password," a customer asks "I cannot sign in," and a human sees a relationship. Python only sees strings until we decide how to represent them.

Think of a document search system as a careful librarian. It does not understand every sentence like a person, but it can organize words, compare patterns, and return likely matches when the collection is clean and the query is reasonable.

> Key mental model: text search is not magic reading; it is controlled comparison between documents and a query.

## 🌍 Why This Matters

Most AI application work eventually touches text: tickets, policies, chat logs, contracts, notes, product docs, code comments, and emails. The job-market skill is not only calling a model API. It is knowing how text enters the system, what must stay private, how search quality is measured, and when results are unsafe to trust.

This month prepares you for later LLM and retrieval-augmented generation work. Before asking an LLM to answer from documents, you need to understand how candidate documents are found.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Document | One searchable piece of text | One help article or policy page |
| Corpus | The full document collection | All articles approved for search |
| Query | What the user asks for | "reset password" |
| Token | A text piece used for comparison | `password`, `reset`, `login` |
| Metadata | Facts about a document | ID, title, department, access level |
| Boundary | What the system is allowed to read | Only approved internal docs |

Text systems fail when boundaries are vague. If a script searches a whole laptop, it may index secrets, private messages, or drafts. If it mixes training examples and evaluation examples, it may look better than it is. If it returns raw snippets from sensitive documents, it can leak information.

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Document:
    document_id: str
    title: str
    access_level: str
    body: str


def validate_document(document: Document) -> None:
    if not document.document_id.startswith("kb-"):
        raise ValueError("Document IDs must come from the approved knowledge base.")
    if document.access_level not in {"public_internal", "support_only"}:
        raise ValueError("Unsupported access level.")
    if len(document.body.strip()) < 20:
        raise ValueError("Document body is too short to search reliably.")


documents = [
    Document(
        document_id="kb-001",
        title="Password reset steps",
        access_level="public_internal",
        body="Users can reset a forgotten password from the account recovery page.",
    ),
    Document(
        document_id="kb-002",
        title="Invoice email update",
        access_level="support_only",
        body="Support agents can update billing email addresses after identity checks.",
    ),
]

for document in documents:
    validate_document(document)

print(f"Loaded {len(documents)} approved documents.")
```

This code models two professional habits: each document has metadata, and the search system rejects content that does not match the approved corpus rules.

## ⚠️ Common Mistakes

- Treating every available text file as safe to index.
- Forgetting that text may contain names, emails, tokens, credentials, or private incidents.
- Mixing private customer text into public portfolio examples.
- Assuming a search result is correct because it "sounds related."
- Re-teaching language basics instead of building on the Core Python string and file lessons.

## 💡 Reminder

Before building text search, decide what documents are allowed in the corpus and what metadata must travel with them.

## 🧼 Clean-Code Lens

- Represent documents with a clear data structure.
- Validate identifiers, access levels, and minimum content length before indexing.
- Keep raw documents separate from search results and reports.
- Avoid global document lists hidden inside helper functions.
- Write tests for allowed and rejected document examples.

## 🧪 Practice Tasks

1. Add a third approved document about account lockouts.
2. Add a validation rule that rejects document IDs containing spaces.
3. Write a small function that returns only documents with `public_internal` access.
4. Explain why private support tickets should not be used in a public portfolio demo.
5. Create a short list of three test queries for this tiny corpus.

## ✅ Knowledge Check

1. What is the difference between a document and a corpus?
2. Why is metadata important in a search system?
3. What can go wrong if a script indexes every `.txt` file it can find?
4. Why should search quality be tested with more than one query?
5. What privacy risk appears when using real support text?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: Document fields, approved prefix, useful body text
END

TASK 2
BEGIN
  CONSIDER: " " not in document_id, ValueError, clear message
END

TASK 3
BEGIN
  CONSIDER: loop, access_level comparison, returned list
END

TASK 4
BEGIN
  CONSIDER: names, emails, incidents, consent, redaction
END

TASK 5
BEGIN
  CONSIDER: password, billing email, locked account
END
```

## 🔗 Resources

- [Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 documentation: Text sequence type](https://docs.python.org/3.14/library/stdtypes.html#text-sequence-type-str)
- [scikit-learn user guide: Text feature extraction](https://scikit-learn.org/stable/modules/feature_extraction.html#text-feature-extraction)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)

## 🧭 Takeaways

- Text must be prepared before it can be searched.
- Search systems need corpus boundaries, metadata, and privacy rules.
- A result that looks related is not automatically correct.
- This month builds the retrieval foundation for later AI assistant work.
