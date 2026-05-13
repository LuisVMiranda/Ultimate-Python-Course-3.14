# Security Review Mindset and Threat Modeling

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain web security review in everyday language.
- Identify assets, actors, trust boundaries, and likely failure paths.
- Build a small threat model for a Python web feature.
- Turn security concerns into concrete review tasks and tests.
- Avoid vague checklist thinking that misses real application behavior.

## 🧠 Layman Explanation

A security review is like inspecting a building before opening it to the public. You check where people enter, what valuables are inside, which doors should stay locked, and what happens if someone tries the wrong key.

In web development, the "building" is your app. The "doors" are routes, forms, APIs, cookies, files, database queries, logs, redirects, and background jobs.

> Key mental model: security review starts by asking what must be protected, who can touch it, and what could go wrong at each boundary.

Threat modeling is the habit of drawing those questions before you start patching random code.

## 🌍 Why This Matters

Real backend work is full of security tradeoffs. A feature can look correct for happy-path users while still leaking private data, accepting forged requests, storing dangerous text, logging secrets, or letting one user access another user's records.

Employers do not expect beginners to be penetration testers. They do expect backend developers to recognize common risks, use safe defaults, write tests for boundaries, and ask for deeper review when the impact is serious.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Web Example |
|---|---|---|
| Asset | Something worth protecting | Password hash, private note, invoice, session cookie |
| Actor | Someone or something using the system | Visitor, logged-in user, admin, scheduled worker |
| Trust boundary | A line where data becomes less trusted | Browser to server, form to database, cookie to session |
| Threat | A realistic way something could go wrong | User changes `owner_id` and reads another account |
| Mitigation | A control that reduces the risk | Ownership check before returning a record |
| Residual risk | What remains after the control | Admin mistakes, stolen browser session, missing monitoring |

Security review is not only about hackers. Bugs, confused users, copied examples, weak defaults, and rushed deployments can create the same damage.

## 💻 Code Example

This example builds a small threat-model helper. It does not secure an app by itself; it helps a developer think clearly before touching code.

```python
from dataclasses import dataclass
from enum import Enum


class RiskLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass(frozen=True)
class Threat:
    asset: str
    boundary: str
    scenario: str
    risk: RiskLevel
    mitigation: str
    test_idea: str


def high_priority_threats(threats: list[Threat]) -> list[Threat]:
    return [threat for threat in threats if threat.risk is RiskLevel.HIGH]


def format_review_plan(threats: list[Threat]) -> str:
    lines = ["Security review plan"]
    for index, threat in enumerate(threats, start=1):
        lines.append(
            f"{index}. [{threat.risk.value}] {threat.asset} via {threat.boundary}: "
            f"{threat.mitigation}; test: {threat.test_idea}"
        )
    return "\n".join(lines)


def private_notes_threat_model() -> list[Threat]:
    return [
        Threat(
            asset="private note content",
            boundary="GET /notes/{id}",
            scenario="A logged-in user guesses another user's note id.",
            risk=RiskLevel.HIGH,
            mitigation="Load the note by id and owner id together.",
            test_idea="Request another user's note and expect 404 or 403.",
        ),
        Threat(
            asset="session cookie",
            boundary="Cookie header",
            scenario="A user edits a cookie value to impersonate someone else.",
            risk=RiskLevel.HIGH,
            mitigation="Sign session data and reject invalid signatures.",
            test_idea="Tamper with the cookie and expect a logged-out response.",
        ),
        Threat(
            asset="public HTML page",
            boundary="note title rendered in HTML",
            scenario="A note title contains markup that runs in another browser.",
            risk=RiskLevel.HIGH,
            mitigation="Escape text before placing it in HTML.",
            test_idea="Render a title containing script-like text and verify escaping.",
        ),
    ]


if __name__ == "__main__":
    model = private_notes_threat_model()
    print(format_review_plan(high_priority_threats(model)))
```

The useful habit is not the `Threat` class itself. The useful habit is converting vague fear into a concrete asset, boundary, scenario, mitigation, and test.

## ⚠️ Common Mistakes

- Saying "add security" without naming the asset being protected.
- Treating logged-in users as automatically trusted.
- Reviewing only forms while ignoring cookies, redirects, logs, files, and background jobs.
- Writing a checklist with no tests or evidence.
- Hiding residual risk because it feels uncomfortable.
- Copying production security claims into a learning project that has not earned them.

## 💡 Reminder

Do not start with tools. Start with the thing that can be harmed.

## 🧼 Clean-Code Lens

- Keep security review notes close to the feature or release checklist.
- Name boundaries precisely: route, cookie, header, SQL query, file path, or job payload.
- Convert every high-risk scenario into at least one test or manual verification step.
- Prefer small mitigation functions that are easy to audit.
- Write residual-risk notes in plain language.

## 🧪 Practice Tasks

1. Choose a private notes, task, or job-tracker app from earlier months.
2. List at least five assets the app must protect.
3. Identify every boundary where browser-controlled data enters the server.
4. Write three high-risk `Threat` entries using the code example structure.
5. Turn each high-risk threat into a test idea.
6. Add one residual-risk note that would require framework or infrastructure support.

## ✅ Knowledge Check

1. What is the difference between an asset and a trust boundary?
2. Why is "logged-in user" not the same as "trusted user"?
3. In the code example, why does each threat include a `test_idea`?
4. What is one residual risk that a beginner project should document honestly?
5. Why should a security review name concrete routes, cookies, or queries?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: asset = protected value; boundary = trust line
  CONSIDER: authenticated users can still misuse access
  CONSIDER: test idea turns concern into evidence
  CONSIDER: stolen sessions, missing monitoring, production hosting
  WATCH: vague "secure the app" language
END
```

## 🔗 Resources

- [Official Python documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [OWASP Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)

## 🧭 Takeaways

- Security review begins with assets, actors, boundaries, and scenarios.
- A threat model should produce review tasks and tests.
- The goal is honest risk reduction, not a magical "secure" label.
