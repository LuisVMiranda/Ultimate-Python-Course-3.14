# 01 - Interview Mindset And Evidence

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a beginner Python interview is trying to measure.
- Separate memorized answers from evidence-backed answers.
- Build a small local evidence card for interview practice.
- Avoid private data, inflated claims, and fake certainty.
- Treat interview preparation as practice, not a guarantee.

## 🧠 Layman Explanation

An interview is not a magic quiz where one perfect sentence wins the job. It is more like a short inspection of how you think, explain, learn, and handle uncertainty.

Good answers usually have three parts: the idea, a small example, and a boundary. The boundary matters because honest developers know what they have tested and what they have not.

> Mental model: an interview answer should show reasoning, not just memory.

## 🌍 Why This Matters

Junior interviews often include basic Python questions, code-reading prompts, project discussion, and behavioral questions. A learner who only memorizes definitions may freeze when the interviewer changes the wording. A learner who practices explaining ideas with evidence can adapt.

This month keeps examples fictional and local. Do not paste real employer code, real customer stories, private repository paths, tokens, or secrets into practice decks.

## 📚 Concept Walkthrough

| Interview Signal | What It Means | Better Practice Habit |
|---|---|---|
| Concept clarity | You can explain a Python idea | Start with plain language |
| Code reasoning | You can trace state changes | Predict before running |
| Project evidence | You can connect work to proof | Use fictional or public-safe examples |
| Honesty | You know your limits | Say what the answer does not prove |
| Communication | You can help another person follow | Use short, structured answers |

## 💻 Code Example

This local script creates an interview evidence card. It blocks unsafe markers before writing a practice note under `generated/month08-interview-evidence/`.

```python
from dataclasses import dataclass
from pathlib import Path


BLOCKED_MARKERS = ("password", "secret", "api key", "real customer", "home address")
OUTPUT_DIR = Path("generated/month08-interview-evidence")


@dataclass(frozen=True)
class EvidenceCard:
    question: str
    plain_answer: str
    example: str
    boundary: str


def combined_text(card: EvidenceCard) -> str:
    return " ".join(
        [card.question, card.plain_answer, card.example, card.boundary]
    ).lower()


def validate_card(card: EvidenceCard) -> list[str]:
    blockers: list[str] = []
    if len(card.plain_answer.split()) < 12:
        blockers.append("plain answer needs more explanation")
    if len(card.example.split()) < 10:
        blockers.append("example needs a concrete practice scenario")
    if "does not prove" not in card.boundary.lower():
        blockers.append("boundary should say what the card does not prove")
    text = combined_text(card)
    for marker in BLOCKED_MARKERS:
        if marker in text:
            blockers.append(f"unsafe marker found: {marker}")
    return blockers


def write_card(card: EvidenceCard) -> Path:
    blockers = validate_card(card)
    if blockers:
        raise ValueError("; ".join(blockers))
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / "evidence-card.md"
    path.write_text(
        f"# {card.question}\n\n{card.plain_answer}\n\nExample: {card.example}\n\nBoundary: {card.boundary}\n",
        encoding="utf-8",
    )
    return path


card = EvidenceCard(
    question="How do you make Python code easier to review?",
    plain_answer="I keep functions small, name values clearly, and separate calculation from file output.",
    example="In a fictional learning-log project, validation returned messages before the script wrote a report.",
    boundary="This answer does not prove job readiness or approval; it shows a practice habit.",
)

print(write_card(card))
```

The card is useful because it gives a learner a repeatable answer shape without pretending to be final interview approval.

## ⚠️ Common Mistakes

- Memorizing one exact answer and panicking when the wording changes.
- Claiming a project is production ready when it is only a practice project.
- Using real private work examples in public notes.
- Answering with jargon before explaining the idea plainly.
- Treating interview preparation as a guarantee of hiring success.

## 💡 Reminder

A strong beginner answer is clear, honest, and supported by a small example.

## 🧼 Clean-Code Lens

- Keep interview practice data structured.
- Validate text before writing public-facing artifacts.
- Keep generated output under a predictable local folder.
- Use explicit blocked markers for secrets and private details.
- Make boundaries part of the artifact, not an afterthought.

## 🧪 Practice Tasks

1. Write one evidence card for a question about functions.
2. Add a warning when an answer has no example.
3. Add a `confidence` field with values `learning`, `practiced`, or `needs review`.
4. Replace the fictional project with another fictional project from earlier course work.
5. Explain why a boundary statement makes an answer stronger.

## ✅ Knowledge Check

1. What is an interview answer trying to show besides memorization?
2. Why should a beginner answer include a boundary?
3. Why is private data dangerous in interview practice notes?
4. What does the code validate before writing the card?
5. Why is a generated practice card not hiring proof?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: reasoning, communication, evidence, learning habit
END

QUESTION 2
BEGIN
  CONSIDER: honesty, limits, no guarantee, no approval
END

QUESTION 3
BEGIN
  CONSIDER: secrets, customers, employer code, public sharing risk
END

QUESTION 4
BEGIN
  CONSIDER: length, concrete example, boundary phrase, blocked markers
END

QUESTION 5
BEGIN
  CONSIDER: practice artifact, human evaluation, no certification
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: The Python Tutorial](https://docs.python.org/3.14/tutorial/index.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- Interview preparation should build reasoning, not memorized scripts.
- Evidence-backed answers include an idea, an example, and a boundary.
- Practice artifacts must avoid secrets, private data, and inflated claims.
- Python can help review practice notes before a learner shares them.

