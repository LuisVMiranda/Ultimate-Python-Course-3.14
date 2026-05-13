# Month 10: Retrieval-Augmented Generation

## 🎯 Month Goal

By the end of this month, you will be able to explain retrieval-augmented generation, prepare a small controlled knowledge base, retrieve relevant evidence, draft grounded answers with citations, evaluate faithfulness, and build a portfolio-ready grounded Q&A prototype without relying on hidden model behavior.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | RAG mental models, grounding, and trust boundaries | Explain why retrieval narrows but does not remove LLM risk |
| 2 | Document preparation, chunking, and metadata | Build a controlled evidence corpus with safe source records |
| 3 | Retrieval, ranking, prompts, and citation selection | Assemble answer context from top-ranked passages |
| 4 | Evaluation, privacy, injection defense, and capstone | Deliver a grounded Q&A prototype with documented limits |

## Lessons

1. `01-rag-mental-models-and-source-grounding.md`
2. `02-preparing-documents-chunks-and-metadata.md`
3. `03-retrieval-ranking-and-citation-selection.md`
4. `04-grounded-answer-drafting-and-validation.md`
5. `05-rag-evaluation-privacy-and-injection-defense.md`
6. `06-grounded-qa-prototype-capstone.md`

## Capstone

Build a grounded Q&A prototype for a small internal support knowledge base. The prototype must load approved document records, split them into searchable passages, retrieve relevant passages for a user question, draft a constrained answer, return citations, and evaluate whether the answer is supported by the retrieved evidence. It must not read arbitrary files, expose private text, obey instructions embedded inside retrieved documents, or claim certainty when the evidence is weak.

## Quality Gates

- Learner can explain the difference between retrieval, generation, grounding, and citation.
- Learner can prepare document chunks with stable IDs and metadata.
- Learner can retrieve passages without exposing the entire corpus.
- Learner can build prompts that separate system rules, user questions, and retrieved evidence.
- Learner can evaluate answer support, citation coverage, prompt-injection risk, and privacy limits before calling a RAG prototype useful.
