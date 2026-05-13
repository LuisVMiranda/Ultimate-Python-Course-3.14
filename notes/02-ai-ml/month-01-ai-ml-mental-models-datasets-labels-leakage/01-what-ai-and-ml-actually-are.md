# What AI And ML Actually Are

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain artificial intelligence and machine learning in plain language.
- Tell the difference between rules, prediction, classification, and regression.
- Identify when a problem is not ready for ML.
- Describe why data quality matters before model choice.
- Frame a small prediction problem without making unrealistic claims.

## 🧠 Layman Explanation

Artificial intelligence is a broad name for software that appears to do tasks people associate with intelligence: sorting messages, recognizing patterns, suggesting next actions, or answering questions. Machine learning is a smaller idea inside that world: instead of writing every rule by hand, you give the computer examples and ask it to find a pattern that can be used on future examples.

> Key mental model: machine learning is not magic decision-making; it is pattern reuse from past examples.

A normal program is like a recipe: if this happens, do that. A machine learning model is more like a worker trained from old cases: it sees similarities and makes a best guess. That guess can be useful, but it can also be wrong, biased, outdated, or impossible to explain if the project is careless.

## 🌍 Why This Matters

AI is now used in customer support triage, search ranking, fraud signals, recommendation systems, document review, medical-adjacent workflows, hiring tools, logistics, and developer tooling. Professional teams do not start by asking "Which model should we use?" They start by asking:

- What decision are we trying to support?
- What examples do we have?
- What would a wrong prediction cost?
- Who could be harmed by bad data or bad automation?
- How will we measure whether the system is useful?

Beginners who learn this early avoid a common career mistake: building impressive demos that cannot be trusted in real work.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| AI | Software that performs tasks associated with intelligence | A support assistant that drafts a reply |
| ML | Software that learns patterns from examples | A classifier trained from old support tickets |
| Model | The learned pattern stored in a usable form | A spam detector after training |
| Feature | Input information the model can use | Message length, category, customer plan |
| Label | The correct answer in training data | `spam` or `not_spam` |
| Classification | Predicting a category | Urgent vs normal support ticket |
| Regression | Predicting a number | Expected delivery time in hours |
| Baseline | A simple comparison point | Always predict the most common category |

## 💻 Code Example

Before training a model, you can often write a tiny rule-based baseline. This helps you understand the problem and gives future ML work something honest to beat.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class SupportTicket:
    subject: str
    body: str
    customer_plan: str


def classify_with_simple_rules(ticket: SupportTicket) -> str:
    urgent_words = {"outage", "security", "breach", "down", "blocked"}
    text = f"{ticket.subject} {ticket.body}".lower()

    if ticket.customer_plan == "enterprise" and any(word in text for word in urgent_words):
        return "urgent"
    if any(word in text for word in {"refund", "invoice", "payment"}):
        return "billing"
    return "normal"


ticket = SupportTicket(
    subject="Production site is down",
    body="Checkout is blocked for all users.",
    customer_plan="enterprise",
)

print(classify_with_simple_rules(ticket))
```

This is not machine learning because the rules were written by a person. It is still valuable because it forces you to define categories, inputs, and failure cases before reaching for a model.

## 🧭 Problem Framing Before Modeling

| Question | Strong Framing | Weak Framing |
|---|---|---|
| What is predicted? | Ticket priority: `urgent`, `billing`, `normal` | "Make support smarter" |
| Who uses it? | Support lead reviewing the queue | Everyone somehow |
| What data exists? | Past tickets with reviewed priority labels | Some chat logs maybe |
| What is risky? | Misclassifying security incidents | "The model will learn" |
| What is success? | Faster triage with fewer missed urgent tickets | High accuracy without context |

## ⚠️ Common Mistakes

- Calling every conditional program "AI."
- Training before defining the prediction target.
- Treating model accuracy as the only business or safety measure.
- Ignoring who is affected by wrong predictions.
- Using sensitive personal data because it is available, not because it is justified.

## 💡 Reminder

Start with the decision, the data, and the cost of mistakes. The model comes later.

## 🧼 Clean-Code Lens

- Keep problem framing in plain language before code.
- Name categories clearly and consistently.
- Separate rule-based baselines from future ML experiments.
- Avoid collecting personal data unless the project truly needs it.
- Write down assumptions so reviewers can challenge them.

## 🧪 Practice Tasks

1. Choose one everyday task, such as sorting emails or recommending study topics, and describe whether it is rules, ML, or neither.
2. Write a short prediction goal using the form: "Given ___, predict ___ so that ___."
3. List three possible features and one label for a support-ticket classifier.
4. Identify one way a wrong prediction could harm a user or business workflow.
5. Improve the simple rule-based classifier by adding one category and one test case idea.

## ✅ Knowledge Check

1. What is the difference between a rule-based program and a machine learning model?
2. Why should a team define the prediction target before choosing a model?
3. In the support-ticket example, which values are features and which value would be the label?
4. Why is a baseline useful even if it is simple?
5. What is one reason an ML project should be rejected or delayed?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: hand-written rules, learned pattern, examples, future cases
END

TASK 2
BEGIN
  CONSIDER: input evidence, target, user decision, measurable outcome
END

TASK 3
BEGIN
  CONSIDER: subject, body, customer_plan, reviewed_priority
END

TASK 4
BEGIN
  CONSIDER: missed urgent case, privacy issue, unfair treatment, wasted work
END

TASK 5
BEGIN
  CONSIDER: explicit category, sample ticket, expected output, edge case
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Google Machine Learning Crash Course: Framing](https://developers.google.com/machine-learning/crash-course/framing/ml-terminology)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)

## 🧭 Takeaways

- AI is broad; ML is learning patterns from examples.
- Good ML work starts with problem framing, not model selection.
- A simple baseline helps reveal whether the task is clear enough to automate.
- Wrong predictions have real costs, so safety and measurement belong at the beginning.

