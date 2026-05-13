# Month 08: NLP, Embeddings, And Semantic Search

## 🎯 Month Goal

By the end of this month, you will be able to explain how text becomes searchable numeric evidence, build a small TF-IDF document search tool, evaluate search quality with realistic queries, and describe the privacy and reliability limits of semantic search before connecting it to LLM or RAG systems.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Text as data and safe preprocessing | Prepare small document collections without leaking private content |
| 2 | Sparse embeddings, TF-IDF, and similarity | Convert documents and queries into comparable vectors |
| 3 | Search indexes, metadata, and result quality | Build a small searchable document index with defensible boundaries |
| 4 | Evaluation, safety review, and capstone | Deliver a documented document search tool |

## Lessons

1. `01-text-as-data-and-language-boundaries.md`
2. `02-tokenization-normalization-and-document-cleaning.md`
3. `03-tfidf-embeddings-and-cosine-similarity.md`
4. `04-building-a-small-document-search-index.md`
5. `05-search-evaluation-privacy-and-failure-modes.md`
6. `06-document-search-tool-capstone.md`

## Capstone

Build a small document search tool for internal support knowledge-base articles. The tool must load a controlled set of text documents, validate metadata, transform text with TF-IDF, rank query results with cosine similarity, show short safe snippets, and include an evaluation report with privacy limits, failure cases, and improvement ideas.

## Quality Gates

- Learner can explain text preprocessing without confusing it with understanding language.
- Learner can compare tokens, vocabulary, sparse vectors, dense embeddings, and cosine similarity.
- Learner can build a small search index without reading arbitrary files or exposing raw private text.
- Learner can evaluate search results with test queries instead of judging from one lucky demo.
- Learner can explain why this month is a search foundation for later LLM and RAG work.
