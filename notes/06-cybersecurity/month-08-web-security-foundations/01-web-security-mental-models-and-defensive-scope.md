# 01 - Web Security Mental Models and Defensive Scope

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain web security as boundary management between browsers, servers, databases, and users.
- Identify common trust boundaries in a Python web application.
- Keep beginner web-security work defensive, local, and authorized.
- Classify review notes without claiming proof of exploitation.
- Use a small Python helper to turn route notes into a review checklist.

## 🧠 Layman Explanation

A web application is like a service counter. A browser walks up to the counter with a request, the server decides what is allowed, the database stores records behind the counter, and the response goes back to the browser.

Security problems happen when the counter trusts the wrong thing. A form field is not automatically honest. A cookie is not automatically enough proof. A database query is not automatically safe. A template is not automatically harmless if it mixes user text with HTML.

> Mental model: every request is a question from outside; the server must decide what it can trust before it answers.

## 🌍 Why This Matters

Most professional Python teams eventually touch web systems: APIs, dashboards, admin tools, internal portals, webhooks, or authentication flows. Even developers who do not specialize in security need to recognize dangerous patterns during code review.

This month does not teach attacking live websites. You will inspect fictional local examples, write review notes, and recommend safer controls. That is the correct beginner path for secure development and application-security foundations.

## 📚 Concept Walkthrough

| Boundary | Plain Meaning | Review Question |
|---|---|---|
| Browser to server | User-controlled request enters the app | Is input validated before use? |
| Server to template | Data becomes HTML | Is output encoded for the right context? |
| Server to database | App code asks for records | Are query values bound safely? |
| Cookie to session | Browser sends state back | Is the cookie protected and verified server-side? |
| User to resource | Person requests a record or action | Is authorization checked on the server? |
| App to logs | Events become evidence | Are secrets and personal data redacted? |

Good web security starts with boring questions. What enters? Who owns it? Where does it go? What control checks it? What evidence supports the review?

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


RISK_KEYWORDS = {
    "template": "output encoding review",
    "html": "output encoding review",
    "sql": "parameterized query review",
    "cookie": "session cookie review",
    "csrf": "state-changing request review",
    "admin": "authorization review",
    "owner": "object ownership review",
}


@dataclass(frozen=True)
class RouteNote:
    route: str
    method: str
    description: str
    owner: str


def classify_route(note: RouteNote) -> list[str]:
    if not note.route.startswith("/"):
        raise ValueError("route must start with /")
    if note.method.upper() not in {"GET", "POST", "PUT", "PATCH", "DELETE"}:
        raise ValueError("unsupported HTTP method for this review")
    if not note.owner.strip():
        raise ValueError("route notes need an owner")

    text = f"{note.route} {note.description}".lower()
    matches = sorted({label for keyword, label in RISK_KEYWORDS.items() if keyword in text})
    if note.method.upper() in {"POST", "PUT", "PATCH", "DELETE"}:
        matches.append("state-changing request review")
    return matches or ["general input validation review"]


if __name__ == "__main__":
    route = RouteNote(
        route="/admin/posts/delete",
        method="POST",
        description="Deletes a blog post owned by another user account",
        owner="web team",
    )
    for item in classify_route(route):
        print(f"- {item}")
```

This helper does not prove a vulnerability. It organizes defensive questions. A professional review still needs code context, tests, owners, and a remediation plan.

## ⚠️ Common Mistakes

- Treating web security as a list of scary bug names instead of boundary checks.
- Reviewing only input validation and forgetting output encoding.
- Assuming a cookie proves authorization without server-side checks.
- Writing exploit-style notes instead of neutral defensive evidence.
- Testing a real website without written authorization.
- Forgetting that review notes can contain sensitive route names, user IDs, tokens, and business logic.

## 💡 Reminder

Defensive web security begins with the data path: request, validation, decision, storage, output, and evidence.

## 🧼 Clean-Code Lens

- Keep review data structured instead of free-form only.
- Validate route names, HTTP methods, owners, and evidence fields.
- Separate classification from report formatting.
- Keep labels neutral and review-focused.
- Store only the minimum evidence needed for remediation.

## 🧪 Practice Tasks

1. Add `risk_level` to `RouteNote` and validate it against `low`, `medium`, and `high`.
2. Add a route note for a profile update form.
3. Add a route note for a search page that renders user-provided text.
4. Explain why `POST` routes usually deserve CSRF review.
5. Rewrite one dramatic finding as a neutral review note.

## ✅ Knowledge Check

1. What is a trust boundary in a web application?
2. Why is a route review not the same as attacking a site?
3. Which boundary is involved when user text is rendered as HTML?
4. Why do state-changing routes need extra attention?
5. Why should review notes avoid secrets and unnecessary personal data?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: trust changes, browser, server, database, user-controlled data
END

CHECK 2
BEGIN
  CONSIDER: authorized local review, evidence, no probing, no bypass attempts
END

CHECK 3
BEGIN
  CONSIDER: server-to-template, output encoding, browser parsing
END

CHECK 4
BEGIN
  CONSIDER: creates/updates/deletes, user intent, CSRF token, authorization
END

CHECK 5
BEGIN
  CONSIDER: privacy, remediation needs, redaction, least evidence
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `http.cookies`](https://docs.python.org/3.14/library/http.cookies.html)
- [OWASP Web Security Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)
- [OWASP Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)

## 🧭 Takeaways

- Web security is mostly careful boundary thinking.
- Beginner security work should be defensive, local, and authorized.
- Neutral review notes help teams fix problems without overclaiming.
