# LLMs As Probabilistic Assistants

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a large language model in everyday language.
- Distinguish generated text from verified facts.
- Identify useful and risky assistant tasks.
- Represent a small assistant request with clean Python data.
- Explain why LLM work needs evaluation from the first prototype.

## 🧠 Layman Explanation

An LLM is like a very fast writing assistant that has learned patterns from enormous amounts of text. When you ask a question, it does not open a truth drawer. It predicts a useful continuation based on the prompt, its training, and any tools or context the application provides.

That makes LLMs powerful for drafts, summaries, classifications, explanations, and transformations. It also means they can sound confident while being wrong, incomplete, or unsafe.

> Key mental model: an LLM produces plausible language; your application must decide what counts as acceptable behavior.

## 🌍 Why This Matters

Many modern Python jobs now include AI features: support assistants, documentation helpers, report summarizers, code-review aids, data-cleaning helpers, and internal chat tools. The professional skill is not just sending a prompt. It is defining the task, limiting the input, checking the output, and measuring whether the assistant helps.

This month uses support-ticket examples because they are realistic and privacy-sensitive. Tickets often contain account details, frustration, ambiguous requests, and instructions that should not be blindly obeyed.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Professional Use |
|---|---|---|
| LLM | A model that generates language from context | Drafting, classification, summarization |
| Prompt | The input instructions and context | Defines the task boundary |
| Completion/response | The model's generated output | Must be checked before use |
| Hallucination | A confident unsupported statement | Requires grounding and evaluation |
| Task boundary | What the assistant is allowed to do | Prevents overbroad automation |
| Evaluation set | Test cases for model behavior | Finds regressions and weak spots |

Useful LLM applications usually start narrow. "Help triage a support ticket into one of four categories" is easier to evaluate than "be a perfect support agent."

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    text: str
    customer_tier: str


@dataclass(frozen=True)
class AssistantTask:
    name: str
    allowed_labels: tuple[str, ...]
    max_input_characters: int


def validate_ticket(ticket: Ticket, task: AssistantTask) -> None:
    if not ticket.ticket_id.startswith("demo-"):
        raise ValueError("Only synthetic demo tickets are allowed.")
    if len(ticket.text.strip()) < 20:
        raise ValueError("Ticket text is too short for useful triage.")
    if len(ticket.text) > task.max_input_characters:
        raise ValueError("Ticket text exceeds the task input limit.")
    if ticket.customer_tier not in {"free", "standard", "enterprise"}:
        raise ValueError("Unsupported customer tier.")


task = AssistantTask(
    name="support_ticket_triage",
    allowed_labels=("billing", "login", "bug", "how_to"),
    max_input_characters=500,
)

ticket = Ticket(
    ticket_id="demo-001",
    text="I cannot sign in after changing my password yesterday.",
    customer_tier="standard",
)

validate_ticket(ticket, task)
print(f"{task.name} can process {ticket.ticket_id}.")
```

This example does not call an LLM yet. That is intentional. Before using any model, the program defines what kind of task is allowed and what kind of input is acceptable.

## ⚠️ Common Mistakes

- Treating an LLM as a database of verified facts.
- Asking for a broad role like "be an expert agent" before defining a measurable task.
- Sending private data into a model call without consent, redaction, or policy review.
- Publishing examples that contain real customer text.
- Evaluating the assistant by reading one impressive response.

## 💡 Reminder

Start with a narrow task that can be checked by code, test cases, or human review.

## 🧼 Clean-Code Lens

- Represent assistant tasks with explicit data structures.
- Validate inputs before building prompts.
- Keep model calls behind a small interface so they can be tested with fakes.
- Store synthetic examples for portfolio demos.
- Separate "generate response" from "accept response."

## 🧪 Practice Tasks

1. Add a new allowed label called `account_closure`.
2. Add a validation rule that rejects ticket text containing an email address.
3. Create three synthetic tickets for the same task.
4. Explain why "answer every customer question" is too broad for a first assistant.
5. Write one evaluation case for a login ticket.

## ✅ Knowledge Check

1. Why is generated text different from verified truth?
2. What makes a task boundary useful?
3. Why should private support tickets not be used in a public demo?
4. What does an evaluation set protect against?
5. Why validate input before calling a model?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: allowed_labels tuple, category meaning, evaluation cases
END

TASK 2
BEGIN
  CONSIDER: simple pattern, reject before prompt, privacy message
END

TASK 3
BEGIN
  CONSIDER: demo prefix, realistic text, supported tier
END

TASK 4
BEGIN
  CONSIDER: scope, measurement, risk, unknown tools
END

TASK 5
BEGIN
  CONSIDER: input ticket, expected label, safe action
END
```

## 🔗 Resources

- [Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 documentation: Text sequence type](https://docs.python.org/3.14/library/stdtypes.html#text-sequence-type-str)
- [OpenAI API documentation: Prompting](https://platform.openai.com/docs/guides/prompting)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)

## 🧭 Takeaways

- LLMs are useful language generators, not automatic truth engines.
- Professional assistant work begins with a bounded task.
- Input validation, privacy rules, and evaluation belong in the first prototype.
- A small assistant can be valuable when its limits are clear.
