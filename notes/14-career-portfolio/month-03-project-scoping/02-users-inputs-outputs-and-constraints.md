# 02 - Users, Inputs, Outputs, And Constraints

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Define one target user for a small utility.
- Identify safe inputs and useful outputs.
- Write constraints that prevent risky project growth.
- Model a utility workflow with Python data.
- Explain why privacy boundaries belong in project scope.

## 🧠 Layman Explanation

A useful utility is like a vending machine. It serves a known person, accepts known inputs, produces known outputs, and refuses things it should not handle.

If the utility accepts anything and promises everything, it becomes hard to test and easy to misuse. A beginner portfolio project should be narrow enough that a reviewer can understand it quickly.

> Mental model: clear inputs and outputs make a project easier to build, test, and explain.

## 🌍 Why This Matters

Professional software work often starts with questions like "Who uses this?", "What data enters?", "What comes out?", and "What should never be accepted?" This lesson practices that thinking before code grows.

| Planning Question | Example Answer | Risk Reduced |
|---|---|---|
| Who uses it? | A Python learner | Vague design |
| What enters? | Fictional local JSON entries | Private data exposure |
| What comes out? | Markdown summary | Unclear deliverable |
| What is refused? | Secrets and personal records | Unsafe sharing |
| What is out of scope? | Login and sync | Feature creep |

## 📚 Concept Walkthrough

Inputs and outputs should be concrete. Constraints should be plain enough that a future reviewer can check them.

| Part | Good Scope Language | Weak Scope Language |
|---|---|---|
| User | "beginner Python learner" | "people" |
| Input | "local JSON file with fictional entries" | "data" |
| Output | "Markdown weekly summary" | "insights" |
| Constraint | "no credentials or real names" | "secure" |
| Refusal | "reject private markers" | "handle errors" |

## 💻 Code Example

This code reviews whether a utility workflow describes user, input, output, and constraints clearly.

```python
from dataclasses import dataclass


PRIVATE_MARKERS = ("password", "secret", "token", "home address", "real customer")


@dataclass(frozen=True)
class UtilityWorkflow:
    user: str
    input_data: str
    output_data: str
    constraints: tuple[str, ...]


def review_workflow(workflow: UtilityWorkflow) -> list[str]:
    issues: list[str] = []
    combined = " ".join((workflow.user, workflow.input_data, workflow.output_data)).lower()
    if "fictional" not in workflow.input_data.lower():
        issues.append("Input should state that sample data is fictional.")
    if "local" not in workflow.input_data.lower():
        issues.append("Input should stay local for this beginner project.")
    if "markdown" not in workflow.output_data.lower():
        issues.append("Output should name the report format.")
    if not workflow.constraints:
        issues.append("At least one constraint is required.")
    for marker in PRIVATE_MARKERS:
        if marker in combined:
            issues.append(f"Private marker found: {marker}")
    return issues


workflow = UtilityWorkflow(
    user="beginner Python learner",
    input_data="local fictional JSON practice entries",
    output_data="Markdown weekly summary",
    constraints=("No credentials", "No real personal records", "No cloud sync"),
)

print(review_workflow(workflow))
```

The private-marker rule is intentionally conservative. It helps learners notice words that need human review before public sharing.

## ⚠️ Common Mistakes

- Saying "user data" without defining what data means.
- Forgetting to say whether sample data is fictional.
- Creating outputs that are too vague to verify.
- Writing privacy as a slogan instead of a concrete refusal.
- Letting one utility become a full application platform.

## 💡 Reminder

If you cannot name the input and output, you do not yet have a scoped utility.

## 🧼 Clean-Code Lens

- Keep risky markers in a constant that can be reviewed.
- Use one function for workflow review.
- Keep the input description separate from output description.
- Return issues instead of raising exceptions for planning feedback.
- Avoid storing real personal examples in course or portfolio data.

## 🧪 Practice Tasks

1. Define the user, input, output, and constraints for a "receipt category helper" using fictional data.
2. Add a rule that warns when output does not mention a file format.
3. Add "private email" to the marker list.
4. Explain why "secure by default" is weaker than a concrete constraint.
5. Rewrite a vague output into a specific output.

## ✅ Knowledge Check

1. Why do small utilities need a target user?
2. Why should beginner portfolio data be fictional?
3. What makes an output easy to verify?
4. Why are constraints part of scope?
5. Why does the code return a list of issues?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: workflow, needs, design choices
END

QUESTION 2
BEGIN
  CONSIDER: privacy, safe sharing, public portfolio
END

QUESTION 3
BEGIN
  CONSIDER: named format, visible result, acceptance check
END

QUESTION 4
BEGIN
  CONSIDER: boundaries, refusal, feature control
END

QUESTION 5
BEGIN
  CONSIDER: multiple problems, planning feedback, no crash
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: strings](https://docs.python.org/3.14/library/stdtypes.html#text-sequence-type-str)
- [GitHub Docs: Managing repository settings and features](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features)

## 🧭 Takeaways

- A scoped utility has one target user and one clear workflow.
- Inputs and outputs should be concrete enough to test.
- Privacy boundaries are design requirements, not afterthoughts.
- Python review helpers can catch vague or risky planning language.

