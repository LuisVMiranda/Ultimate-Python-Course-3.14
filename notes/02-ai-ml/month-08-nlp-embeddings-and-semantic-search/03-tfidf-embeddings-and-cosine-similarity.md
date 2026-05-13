# TF-IDF Embeddings And Cosine Similarity

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a text embedding as a numeric representation of text.
- Describe how TF-IDF scores words by usefulness in a corpus.
- Use scikit-learn to vectorize documents and a query.
- Rank documents with cosine similarity.
- Compare sparse TF-IDF vectors with dense neural embeddings.

## 🧠 Layman Explanation

An embedding is a way to turn text into numbers so a computer can compare it. In this lesson, the numbers are not created by a neural network. They come from TF-IDF, a classic method that gives more weight to words that help distinguish one document from the rest.

Imagine every document gets a checklist of vocabulary words. Common words such as "the" do not help much. Words such as "invoice," "password," or "lockout" may help a lot if they point to a smaller part of the corpus.

> Key mental model: TF-IDF is an inspectable embedding baseline for text search.

## 🌍 Why This Matters

Modern AI systems often use dense neural embeddings, but TF-IDF remains valuable for learning, baselines, lightweight search, and debugging. It is fast, local, explainable, and does not send text to an external service.

A professional search workflow often starts with a simple baseline before adding more expensive or less transparent methods.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Vocabulary | Known searchable terms | Columns in the text vector |
| Term frequency | How often a term appears | More mentions may matter |
| Inverse document frequency | How rare a term is across documents | Rare useful terms get more weight |
| Sparse vector | Mostly zeros | Efficient for large vocabularies |
| Dense embedding | Many numeric dimensions | Often produced by neural models |
| Cosine similarity | Direction comparison | Ranks text by vector similarity |

TF-IDF does not understand meaning like a person. It mainly notices word overlap weighted by how distinctive words are. That makes it a strong baseline and a limited semantic method.

## 💻 Code Example

```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


documents = [
    "Reset a forgotten password from the account recovery page.",
    "Update the invoice email after completing identity checks.",
    "Unlock an account after too many failed login attempts.",
]

titles = [
    "Password reset",
    "Invoice email update",
    "Account lockout",
]

vectorizer = TfidfVectorizer(lowercase=True, stop_words="english")
document_vectors = vectorizer.fit_transform(documents)
query_vector = vectorizer.transform(["cannot sign in after failed attempts"])

scores = cosine_similarity(query_vector, document_vectors).ravel()
ranked_indexes = scores.argsort()[::-1]

for index in ranked_indexes:
    print(f"{scores[index]:.3f} - {titles[index]}")
```

The query is transformed with the same vectorizer that was fitted on the documents. That matters because documents and queries must share the same vocabulary columns.

## ⚠️ Common Mistakes

- Fitting one vectorizer on documents and a different vectorizer on queries.
- Treating TF-IDF search as true language understanding.
- Forgetting that short queries may have no known vocabulary terms.
- Comparing scores across different corpora as if they mean the same thing.
- Sending sensitive documents to hosted embedding services without approval.

## 💡 Reminder

Use TF-IDF as a transparent baseline: if it performs poorly, write down why before replacing it.

## 🧼 Clean-Code Lens

- Keep vectorizer fitting in one controlled indexing step.
- Reuse the fitted vectorizer for every query.
- Store document titles and IDs beside vectors, not inside raw result strings.
- Handle empty queries and zero-match results explicitly.
- Separate ranking logic from display formatting.

## 🧪 Practice Tasks

1. Add a fourth document about changing a shipping address.
2. Print the vocabulary terms learned by the vectorizer.
3. Add a function that returns the top `n` titles for a query.
4. Test a query that contains no known words and describe the result.
5. Compare `stop_words=None` with `stop_words="english"` for one query.

## ✅ Knowledge Check

1. What is an embedding in this lesson?
2. Why does TF-IDF reduce the value of very common words?
3. Why must documents and queries use the same fitted vectorizer?
4. What does cosine similarity compare?
5. What is one limitation of TF-IDF compared with dense neural embeddings?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: document list, title list, refit vectorizer
END

TASK 2
BEGIN
  CONSIDER: get_feature_names_out, sorted or printed terms
END

TASK 3
BEGIN
  CONSIDER: query vector, scores, argsort, top n
END

TASK 4
BEGIN
  CONSIDER: zero vector, low scores, no confident match
END

TASK 5
BEGIN
  CONSIDER: vocabulary changes, query ranking, explanation
END
```

## 🔗 Resources

- [Python 3.14 documentation: Data structures](https://docs.python.org/3.14/tutorial/datastructures.html)
- [Python 3.14 documentation: Sorting techniques](https://docs.python.org/3.14/howto/sorting.html)
- [scikit-learn documentation: `TfidfVectorizer`](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html)
- [scikit-learn documentation: `cosine_similarity`](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html)

## 🧭 Takeaways

- TF-IDF converts documents into sparse numeric vectors.
- Cosine similarity can rank a query against document vectors.
- The same fitted vectorizer must transform documents and queries.
- TF-IDF is a strong baseline, not a complete model of meaning.
