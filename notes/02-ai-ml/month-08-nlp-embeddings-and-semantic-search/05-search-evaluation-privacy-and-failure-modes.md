# Search Evaluation, Privacy, And Failure Modes

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why search systems need evaluation queries.
- Build a small search evaluation checklist.
- Identify common false positive and false negative cases.
- Describe privacy risks in document search results.
- Write a short search-quality report for a portfolio project.

## 🧠 Layman Explanation

A search demo is like asking one friend whether a bridge is strong. A search evaluation is like testing the bridge with different loads, weather, and inspection notes. One good query does not prove a search tool works.

In document search, evaluation means choosing realistic queries, writing down expected useful documents, running the search, and reviewing whether the ranking helps the user.

> Key mental model: search quality is judged by repeated evidence, not by one impressive match.

## 🌍 Why This Matters

Search failures can waste time, hide important policies, or expose the wrong information. In AI applications, bad retrieval can also cause an assistant to answer from the wrong source. The later RAG months will depend on this habit: inspect retrieval before blaming or trusting the generator.

Privacy review is part of quality. A search tool that finds the right document but exposes private snippets may still be unacceptable.

## 📚 Concept Walkthrough

| Failure Mode | Plain Meaning | Example |
|---|---|---|
| False positive | Wrong document ranks highly | Billing article appears for login query |
| False negative | Useful document is missing | Lockout article not returned for sign-in query |
| Vocabulary mismatch | User and docs use different words | "sign in" versus "login" |
| Sensitive snippet | Result exposes private text | Email or incident note shown in preview |
| Stale document | Search returns outdated guidance | Old policy outranks current policy |

Evaluation does not need to start with advanced metrics. A small table of queries, expected documents, actual top result, and notes is enough for a beginner portfolio project.

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class EvaluationCase:
    query: str
    expected_document_id: str


@dataclass(frozen=True)
class EvaluationResult:
    query: str
    expected_document_id: str
    top_document_id: str | None
    passed: bool


def evaluate_top_result(index, cases: list[EvaluationCase]) -> list[EvaluationResult]:
    results = []
    for case in cases:
        matches = index.search(case.query, limit=1)
        top_document_id = matches[0].document_id if matches else None
        results.append(
            EvaluationResult(
                query=case.query,
                expected_document_id=case.expected_document_id,
                top_document_id=top_document_id,
                passed=top_document_id == case.expected_document_id,
            )
        )
    return results


def summarize_pass_rate(results: list[EvaluationResult]) -> float:
    if not results:
        raise ValueError("At least one evaluation result is required.")
    passed_count = sum(result.passed for result in results)
    return passed_count / len(results)
```

This example expects an object with a `.search()` method like the index from the previous lesson. That keeps evaluation independent from one specific implementation.

## ⚠️ Common Mistakes

- Testing only the query used in the demo.
- Writing expected results after seeing the output.
- Ignoring bad results because the code runs without errors.
- Showing raw private snippets in evaluation reports.
- Treating TF-IDF score values as universal confidence scores.

## 💡 Reminder

Write evaluation cases before tuning the search system. Otherwise, you may tune toward your favorite result instead of real user needs.

## 🧼 Clean-Code Lens

- Store evaluation cases as data.
- Keep evaluation separate from index construction.
- Report pass rate and examples of failures.
- Include privacy notes in the quality report.
- Avoid saving raw sensitive query logs.

## 🧪 Practice Tasks

1. Write five realistic evaluation cases for the support knowledge base.
2. Add a result field called `notes` for human review.
3. Create one query that should intentionally produce no confident match.
4. Write a privacy checklist for snippets and query logs.
5. Explain why top-1 pass rate is useful but incomplete.

## ✅ Knowledge Check

1. What is a false positive in search?
2. What is a false negative in search?
3. Why should expected results be written before tuning?
4. Why are query logs privacy-sensitive?
5. Why can the same TF-IDF score mean different things in different corpora?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: query, expected document ID, realistic wording
END

TASK 2
BEGIN
  CONSIDER: dataclass field, reviewer comment, failure explanation
END

TASK 3
BEGIN
  CONSIDER: unknown topic, low score threshold, empty result
END

TASK 4
BEGIN
  CONSIDER: emails, names, secrets, retention, redaction
END

TASK 5
BEGIN
  CONSIDER: top result, ranking depth, partial usefulness, review notes
END
```

## 🔗 Resources

- [Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 documentation: Exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [scikit-learn user guide: Metrics and scoring](https://scikit-learn.org/stable/modules/model_evaluation.html)
- [NIST Privacy Framework](https://www.nist.gov/privacy-framework)

## 🧭 Takeaways

- Search quality needs multiple evaluation queries.
- Wrong results are evidence, not embarrassment.
- Query logs and snippets can expose private information.
- Search evaluation prepares you for responsible RAG evaluation later.
