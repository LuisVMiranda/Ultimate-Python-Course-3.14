# 01 - Security Mindset and Ethical Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain secure coding in everyday language.
- Separate defensive review from unauthorized testing.
- Identify assets, actors, actions, and trust boundaries in a small Python program.
- Build a local-only risk summary without touching real systems.
- Describe why security work needs written scope.

## 🧠 Layman Explanation

Secure coding is like checking the locks, windows, and fire exits before opening a shop. You are not trying to break into another shop. You are making sure your own shop does not accidentally leave the back door open.

In Python, the "doors" are often simple things: text typed by a user, a filename, a config value, a log line, a command argument, or a JSON field from another system.

> Mental model: security starts when you ask, "What could this data do if it is wrong, hostile, private, too large, or used in the wrong place?"

## 🌍 Why This Matters

Professional developers are expected to protect users, companies, and teammates. Even a beginner script can leak a token, overwrite the wrong file, trust a fake email address, or print private data into a shared log.

Cybersecurity lessons in this course are defensive. They teach you to inspect your own code, build safer tools, and support authorized review. They do not teach intrusion, credential theft, bypassing controls, or testing systems you do not own or have written permission to assess.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Professional Use |
|---|---|---|
| Asset | Something worth protecting | Account data, files, tokens, logs, reports |
| Actor | Who or what interacts with the program | User, teammate, scheduler, API, attacker |
| Trust boundary | A line where data becomes less certain | CLI input, uploaded file, network response |
| Scope | The allowed area of work | Local fixtures, training app, written test target |
| Defensive action | A safety improvement | Validate input, redact secrets, add tests |

Security work is not only about "bad people." Bugs, typos, stale files, copied commands, and confusing defaults also cause incidents. A security mindset makes ordinary code more careful.

## 💻 Code Example

The following script classifies a local training scenario. It does not scan, connect, or attack anything.

```python
from dataclasses import dataclass


ALLOWED_ACTIONS = {"review_code", "validate_input", "redact_log", "write_tests"}


@dataclass(frozen=True)
class SecurityScenario:
    asset: str
    actor: str
    action: str
    has_written_scope: bool
    touches_external_system: bool


def classify_scenario(scenario: SecurityScenario) -> list[str]:
    findings: list[str] = []

    if scenario.action not in ALLOWED_ACTIONS:
        findings.append("Stop: action is outside this defensive lesson scope.")

    if not scenario.has_written_scope:
        findings.append("Get written scope before security testing.")

    if scenario.touches_external_system:
        findings.append("Use local fixtures instead of touching external systems.")

    if not scenario.asset.strip():
        findings.append("Name the asset before judging risk.")

    if not findings:
        findings.append("Proceed with defensive local review.")

    return findings


def main() -> None:
    example = SecurityScenario(
        asset="training signup form",
        actor="course learner",
        action="validate_input",
        has_written_scope=True,
        touches_external_system=False,
    )
    for finding in classify_scenario(example):
        print(f"- {finding}")


if __name__ == "__main__":
    main()
```

This code models an important habit: decide whether the work is allowed before doing technical work.

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Safer Habit |
|---|---|---|
| "I was just curious" testing | Curiosity is not authorization | Get written scope |
| Testing a live target first | You may disrupt or violate rules | Use local fixtures |
| Calling everything hacking | Blurs defensive and offensive work | Name the exact review task |
| Ignoring logs and files | Private data often leaks there | Review outputs and evidence |
| Skipping tests | Risk rules drift silently | Add regression checks |

## 💡 Reminder

Security work begins with permission, scope, and a clear defensive goal.

## 🧼 Clean-Code Lens

- Name the asset being protected.
- Keep risky decisions in small functions.
- Return findings instead of printing from deep logic.
- Prefer local fixtures when teaching or practicing.
- Make unsafe or out-of-scope states explicit.

## 🧪 Practice Tasks

1. Write three defensive security tasks that are clearly in scope for your own local project.
2. Write three tasks that should stop until written authorization exists.
3. Extend the scenario fields with `environment`, such as `local`, `training`, or `production`.
4. Add one more allowed action that still stays defensive.

## ✅ Knowledge Check

1. What is the difference between an asset and an actor?
2. Why is written scope required before security testing?
3. Why should a beginner use local fixtures first?
4. What makes an action defensive instead of unauthorized?
5. Why should risk decisions be returned as data instead of hidden inside print calls?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: asset, actor, action, written scope, local fixture
  WATCH: no live target, no credential guessing, no probing
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: protected thing, participant, permission, local safety, testable output
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 Tutorial: Errors and Exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [OWASP Code Review Guide](https://owasp.org/www-project-code-review-guide/)
- [CISA Secure by Design](https://www.cisa.gov/securebydesign)

## 🧭 Takeaways

- Secure coding is defensive engineering.
- Permission and scope come before technical action.
- Trust boundaries appear in ordinary Python inputs and outputs.
- Small risk-classification functions are easier to test and review.
- Good security habits protect users and teammates before incidents happen.
