# Portfolio Capstone Scope And Success Criteria

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Choose a small AI application idea that can be finished and evaluated.
- Define user value, non-goals, risks, and success criteria.
- Separate portfolio evidence from production claims.
- Write a simple capstone brief that guides implementation.
- Avoid vague AI projects that cannot be tested.

## 🧠 Layman Explanation

A portfolio capstone is like a job interview you can run before the interview. Instead of saying "I know AI," you show a small working system, explain why you built it that way, and prove how you checked it.

The best capstone is not the biggest idea. It is the clearest idea with evidence. A tiny support assistant with source citations, privacy rules, tests, and evaluation notes says more about professional judgment than a huge chatbot that nobody can verify.

> Key mental model: a portfolio AI app should be small enough to inspect and serious enough to defend.

## 🌍 Why This Matters

Hiring teams do not only ask whether an AI feature can produce text. They ask whether it solves a real problem, handles bad inputs, protects data, reports limitations, and can be changed safely. A clear scope makes those questions answerable.

This month uses a support knowledge assistant because it connects many previous topics: documents, retrieval, structured outputs, evaluation, service boundaries, privacy, and monitoring.

## 📚 Concept Walkthrough

| Planning Item | Plain Meaning | Professional Purpose |
|---|---|---|
| User | Who the app helps | Prevents generic demos |
| Job to be done | The useful task | Keeps features focused |
| Source boundary | What knowledge is allowed | Reduces hallucination and leakage |
| Success criteria | What "good enough" means | Makes evaluation possible |
| Non-goals | What the app will not do | Prevents scope creep |
| Risk register | What can go wrong | Guides tests and review |

For this capstone, the app will answer questions from an approved support knowledge base. It will refuse unsupported questions instead of inventing answers.

## 💻 Code Example

```python
from dataclasses import dataclass, asdict
import json


@dataclass(frozen=True)
class CapstoneBrief:
    app_name: str
    target_user: str
    user_task: str
    allowed_sources: list[str]
    success_criteria: list[str]
    non_goals: list[str]
    top_risks: list[str]


def build_brief() -> CapstoneBrief:
    return CapstoneBrief(
        app_name="Support Knowledge Assistant",
        target_user="support agents handling common account questions",
        user_task="draft a grounded first response from approved help notes",
        allowed_sources=["billing-policy", "login-help", "refund-rules"],
        success_criteria=[
            "answer cites at least one approved source",
            "unsupported questions return a refusal",
            "no raw private customer data is stored in monitoring events",
            "evaluation suite passes known grounding and privacy cases",
        ],
        non_goals=[
            "no live customer actions",
            "no autonomous refunds",
            "no external API dependency in the learning prototype",
        ],
        top_risks=[
            "hallucinated policy details",
            "prompt injection inside user questions",
            "logging sensitive text",
        ],
    )


def export_brief(brief: CapstoneBrief) -> str:
    return json.dumps(asdict(brief), indent=2)


if __name__ == "__main__":
    print(export_brief(build_brief()))
```

The brief is data, not just prose. That makes it easier to review, version, and compare against the final project.

## ⚠️ Common Mistakes

- Choosing a project so broad that evaluation becomes impossible.
- Saying "AI assistant" without naming the user, task, and allowed sources.
- Listing accuracy as a goal without defining test cases or review evidence.
- Pretending a local prototype is production-ready.
- Ignoring privacy and misuse because the dataset is small.

## 💡 Reminder

Start with the smallest useful workflow that can produce visible evidence: input, source lookup, answer, validation, tests, and a handoff note.

## 🧼 Clean-Code Lens

- Keep the project brief in structured data so it can be reviewed.
- Treat non-goals as real engineering constraints.
- Name risks before choosing features.
- Keep source names explicit instead of relying on hidden global assumptions.
- Avoid adding libraries until the standard-library prototype proves the workflow.

## 🧪 Practice Tasks

1. Write a capstone brief for a different AI app, such as a meeting-note summarizer or product FAQ assistant.
2. Add two success criteria that can be tested without human opinion.
3. Add two non-goals that prevent unsafe automation.
4. Add one privacy risk and one reliability risk.
5. Rewrite a vague project name into a specific user task.

## ✅ Knowledge Check

1. Why is a smaller evaluated AI app often stronger portfolio evidence than a large untested chatbot?
2. What is the difference between a success criterion and a non-goal?
3. Why should allowed sources be named before implementation starts?
4. What risk appears when a capstone stores raw user questions in logs?
5. Which part of the brief helps prevent scope creep?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: inspectable, testable, defensible, evidence
END

QUESTION 2
BEGIN
  DEFINE: success means must happen
  DEFINE: non-goal means intentionally out of scope
END

QUESTION 3
BEGIN
  CONSIDER: grounding, access control, hallucination prevention
END

QUESTION 4
BEGIN
  WATCH: privacy leak, sensitive text, long-term retention
END

QUESTION 5
BEGIN
  FIND: non_goals, user_task, allowed_sources
END
```

## 🔗 Resources

- [Official Python documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python documentation: json](https://docs.python.org/3.14/library/json.html)
- [OpenAI documentation: Retrieval](https://platform.openai.com/docs/guides/retrieval)
- [OpenAI documentation: Structured model outputs](https://platform.openai.com/docs/guides/structured-outputs)

## 🧭 Takeaways

- A capstone needs a user, task, source boundary, success criteria, non-goals, and risks.
- Portfolio evidence should be testable and honest.
- Scope is a safety tool, not just a planning tool.
