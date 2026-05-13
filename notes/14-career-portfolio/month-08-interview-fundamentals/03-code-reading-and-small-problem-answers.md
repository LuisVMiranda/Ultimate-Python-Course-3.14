# 03 - Code Reading And Small Problem Answers

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Trace a short Python snippet before running it.
- Explain state changes in simple language.
- Build a code-reading prompt card for practice.
- Distinguish prediction from proof.
- Avoid unsafe or unrealistic interview drills.

## 🧠 Layman Explanation

Code reading is like following a recipe step by step. You watch each variable change, then predict what the program prints or returns.

The goal is not to guess quickly. The goal is to explain the path from input to output.

> Mental model: trace the state, then explain the result.

## 🌍 Why This Matters

Many beginner interviews include a short snippet and ask "What does this print?" or "What is wrong with this function?" These questions test careful reading, not trivia. The same skill appears in debugging, code review, and production support.

Use local fictional snippets for practice. Do not use private work code, challenge-bank leaks, or copied proprietary interview questions.

## 📚 Concept Walkthrough

| Step | Question To Ask | Why It Helps |
|---|---|---|
| Inputs | What values enter the code? | Prevents vague reasoning |
| Branches | Which path runs? | Clarifies control flow |
| Mutation | Which value changes? | Catches list/dict surprises |
| Output | What is printed or returned? | Separates side effect from result |
| Boundary | What does this not prove? | Keeps practice honest |

## 💻 Code Example

This script stores a fictional code-reading card and checks whether the explanation mentions the key state changes.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class CodeReadingCard:
    prompt: str
    expected_output: str
    key_steps: tuple[str, ...]
    explanation: str


def review_explanation(card: CodeReadingCard) -> list[str]:
    missing: list[str] = []
    lowered = card.explanation.lower()
    for step in card.key_steps:
        if step.lower() not in lowered:
            missing.append(step)
    if card.expected_output.lower() not in lowered:
        missing.append("expected output")
    return missing


card = CodeReadingCard(
    prompt="Trace a loop that counts completed fictional tasks.",
    expected_output="2",
    key_steps=("starts at zero", "increments for done", "skips blocked"),
    explanation=(
        "The counter starts at zero. It increments for done tasks and skips blocked tasks, "
        "so the expected output is 2."
    ),
)

missing_steps = review_explanation(card)
print("ready" if not missing_steps else missing_steps)
```

The checker does not know whether the explanation is beautiful. It only catches missing reasoning steps that a human reviewer should see.

## ⚠️ Common Mistakes

- Running the code before making a prediction.
- Ignoring whether a function prints or returns.
- Forgetting that lists and dictionaries can be changed in place.
- Explaining only the final answer and not the reasoning.
- Practicing with private or leaked interview material.

## 💡 Reminder

In code-reading answers, the path matters as much as the final output.

## 🧼 Clean-Code Lens

- Store prompts, expected output, and key steps separately.
- Keep validation deterministic.
- Avoid executing arbitrary code from prompt text.
- Review explanations as text, not as live code.
- Use fictional examples that can be shared safely.

## 🧪 Practice Tasks

1. Create a card for a function that returns early.
2. Create a card for a list that is appended to inside a loop.
3. Add a warning when an explanation has fewer than twenty words.
4. Explain the difference between printed output and returned value.
5. Write one debugging question for a missing `return` statement.

## ✅ Knowledge Check

1. What should you do before running a code-reading snippet?
2. Why is mutation important when tracing lists or dictionaries?
3. Why does the checker avoid executing prompt text?
4. What is the difference between output and reasoning?
5. Why should practice snippets be fictional and local?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: predict, trace inputs, branches, mutation, output
END

QUESTION 2
BEGIN
  CONSIDER: in-place change, shared object, final state
END

QUESTION 3
BEGIN
  CONSIDER: safety, arbitrary code risk, text review only
END

QUESTION 4
BEGIN
  CONSIDER: final value, steps, explanation, evidence
END

QUESTION 5
BEGIN
  CONSIDER: no private code, no leaked questions, safe sharing
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: More Control Flow Tools](https://docs.python.org/3.14/tutorial/controlflow.html)
- [Official Python 3.14 documentation: Data Structures](https://docs.python.org/3.14/tutorial/datastructures.html)
- [Official Python 3.14 documentation: Built-in Types](https://docs.python.org/3.14/library/stdtypes.html)

## 🧭 Takeaways

- Code-reading practice starts with prediction.
- Good answers explain variable changes, branches, and output.
- Local text-based review avoids unsafe execution.
- Tracing code is a practical job skill, not only an interview drill.

