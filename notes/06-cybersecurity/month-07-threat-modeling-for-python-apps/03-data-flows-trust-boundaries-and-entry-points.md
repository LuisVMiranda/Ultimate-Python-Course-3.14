# 03 - Data Flows, Trust Boundaries, and Entry Points

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain data flows and trust boundaries in everyday language.
- Identify entry points in a Python application.
- Document where data changes trust level.
- Label data flows that need validation, authentication, authorization, or redaction.
- Use Python to check a simple data-flow inventory for missing boundary details.

## 🧠 Layman Explanation

A data flow is a path that information takes through the app. A trust boundary is a line where the app should stop assuming data is safe.

If a browser submits a form to a Python server, the data crosses from the user's device into server code. That crossing is a trust boundary. The app should validate, authenticate, authorize, log carefully, and avoid leaking secrets.

> Mental model: every arrow that crosses a trust boundary deserves a question.

## 🌍 Why This Matters

Many security bugs happen where data crosses boundaries: request bodies, uploaded files, webhook payloads, environment variables, queue messages, shell arguments, and database records. Python developers who can map these flows write better validators, tests, logs, and access checks.

Threat models do not need beautiful diagrams to be useful. A table of flows can be enough when it is accurate and reviewable.

## 📚 Concept Walkthrough

| Concept | Plain Meaning | Review Question |
|---|---|---|
| Entry point | Place where data enters | Who can send this data? |
| Data flow | Movement from source to destination | What changes hands? |
| Trust boundary | Change in trust level | What must be checked here? |
| Data store | Persistent location | Who can read, update, delete? |
| Exit point | Place where data leaves | Could this reveal sensitive data? |
| Control | Defensive requirement | Is it implemented and tested? |

Examples include API request to handler, handler to database, worker to email provider, CLI argument to file operation, and uploaded CSV to parser.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DataFlow:
    flow_id: str
    source: str
    destination: str
    data: str
    crosses_trust_boundary: bool
    controls: tuple[str, ...]


REQUIRED_BOUNDARY_CONTROLS = {"validation", "authentication", "authorization"}


def review_data_flows(flows: list[DataFlow]) -> list[str]:
    findings: list[str] = []
    seen_ids: set[str] = set()
    for flow in flows:
        if flow.flow_id in seen_ids:
            findings.append(f"{flow.flow_id}: duplicate flow ID")
        seen_ids.add(flow.flow_id)

        controls = {control.strip().lower() for control in flow.controls}
        if flow.crosses_trust_boundary:
            missing = sorted(REQUIRED_BOUNDARY_CONTROLS - controls)
            if missing:
                findings.append(f"{flow.flow_id}: missing boundary controls: {', '.join(missing)}")
        if "secret" in flow.data.lower() and "redaction" not in controls:
            findings.append(f"{flow.flow_id}: secret-like data flow needs redaction control")
    return findings


if __name__ == "__main__":
    flows = [
        DataFlow(
            "DF1",
            "browser login form",
            "Python login handler",
            "email and password",
            True,
            ("validation", "authentication", "rate limit", "redaction"),
        ),
        DataFlow(
            "DF2",
            "Python login handler",
            "session cookie",
            "signed session token",
            True,
            ("validation", "authentication", "authorization", "redaction"),
        ),
    ]
    print(review_data_flows(flows) or ["data flows ready for review"])
```

This example checks for missing review controls. It does not prove the controls are implemented; it helps reviewers notice gaps.

## ⚠️ Common Mistakes

- Drawing components but not arrows.
- Marking every internal function call as a boundary and losing focus.
- Forgetting CLI, file, queue, and scheduled-job entry points.
- Treating data from the database as automatically safe.
- Logging sensitive data when documenting flows.
- Saying "validated" without linking to a test or code owner.

## 💡 Reminder

Data flow review is about where trust changes, not about making the diagram pretty.

## 🧼 Clean-Code Lens

- Store flows as structured records before rendering diagrams or reports.
- Keep control names consistent.
- Validate duplicate IDs and missing boundary controls.
- Separate model completeness checks from security conclusions.
- Redact sensitive flow descriptions before sharing outside the approved team.

## 🧪 Practice Tasks

1. Add a `data_classification` field to `DataFlow`.
2. Add a rule that file uploads require a `size limit` control.
3. Write three flows for a password reset feature.
4. Add one flow for a background queue message.
5. Convert the findings into a Markdown checklist.

## ✅ Knowledge Check

1. What is a trust boundary?
2. Why are data flows more useful than component lists alone?
3. What are three common Python app entry points?
4. Why can database data still need validation or authorization?
5. What does the example prove and what does it not prove?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: trust changes, external to internal, privilege boundary
END

CHECK 2
BEGIN
  CONSIDER: movement, source, destination, controls
END

CHECK 3
BEGIN
  CONSIDER: HTTP request, CLI argument, file upload, webhook, queue
END

CHECK 4
BEGIN
  CONSIDER: stale data, tampering, ownership, output encoding
END

CHECK 5
BEGIN
  CONSIDER: checklist validation, not implementation proof, human review
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `collections`](https://docs.python.org/3.14/library/collections.html)
- [OWASP Threat Modeling Process: data flow diagrams](https://owasp.org/www-community/Threat_Modeling_Process)
- [OWASP Threat Model Library](https://owasp.org/www-project-threat-model-library/)

## 🧭 Takeaways

- Entry points and trust boundaries are high-value review targets.
- A simple table can model flows well enough for early design review.
- Boundary controls should be named, owned, and later verified with evidence.
