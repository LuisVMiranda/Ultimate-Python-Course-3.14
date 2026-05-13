# Status Reports, Alerts, And Privacy

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Turn device statuses into a useful local report.
- Separate alert decisions from alert delivery.
- Redact or avoid sensitive device-like details in portfolio output.
- Explain why production alerting needs authentication, authorization, auditing, and operator workflow.

## 🧠 Layman Explanation

A status report is the clean note you hand to a team lead. It should say what needs attention without dumping every private detail from the devices. An alert is a stronger signal that someone may need to act. In this course, alerts stay local and printed or written to a file.

> Key mental model: a report should help people decide, not leak everything the system knows.

This lesson does not send email, text messages, webhooks, or broker messages. Delivery systems are useful, but they require credentials, rate limits, abuse protection, and operational ownership.

## 🌍 Why This Matters

Monitoring projects often become portfolio pieces. Public portfolios should not teach learners to expose exact building layouts, customer names, device serials, IP addresses, or secrets. A strong report summarizes status using fictional labels and counts.

| Report item | Safe for this capstone? | Reason |
|---|---|---|
| Fictional label like `greenhouse-a` | Yes | Demonstrates grouping without real identity |
| Exact room number or customer name | No | Can expose private or physical details |
| Count of warning devices | Yes | Useful without raw payloads |
| Full raw event dump | Usually no | Too much unnecessary detail |
| Local report path | Yes, if chosen by the learner | No hidden network delivery |

## 📚 Concept Walkthrough

The capstone should classify local statuses and write a compact report:

- Summary counts.
- A small list of devices needing attention.
- Reasons written in plain language.
- Rejection counts from validation.
- A simulation boundary note.

The system should not deliver real alerts. Instead, it should build `AlertDecision` values. A future adapter could deliver those decisions after proper authentication, authorization, rate limiting, audit logging, and operational approval.

## 💻 Code Example

```python
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DeviceStatus:
    label: str
    state: str
    reason: str


@dataclass(frozen=True)
class AlertDecision:
    label: str
    severity: str
    reason: str


def sanitize_label(label: str) -> str:
    safe = []
    for char in label.lower():
        if char.isalnum() or char == "-":
            safe.append(char)
    cleaned = "".join(safe).strip("-")
    return cleaned[:32] or "device-demo"


def build_alerts(statuses: list[DeviceStatus]) -> list[AlertDecision]:
    alerts: list[AlertDecision] = []
    for status in statuses:
        if status.state == "warning":
            alerts.append(AlertDecision(sanitize_label(status.label), "review", status.reason))
        elif status.state == "stale":
            alerts.append(AlertDecision(sanitize_label(status.label), "urgent-review", status.reason))
    return alerts


def write_status_report(path: Path, statuses: list[DeviceStatus], rejected_count: int) -> None:
    counts: dict[str, int] = {}
    for status in statuses:
        counts[status.state] = counts.get(status.state, 0) + 1
    alerts = build_alerts(statuses)
    lines = [
        "# Simulated Connected Monitoring Report",
        "",
        "This local report uses fictional device labels and does not deliver real alerts.",
        "",
        "## Summary",
    ]
    for state in sorted(counts):
        lines.append(f"- {state}: {counts[state]}")
    lines.append(f"- rejected readings: {rejected_count}")
    lines.extend(["", "## Attention Needed"])
    if not alerts:
        lines.append("- none")
    for alert in alerts:
        lines.append(f"- {alert.label}: {alert.severity} - {alert.reason}")
    lines.extend(["", "## Production Gaps", "- add authenticated transport, secure alert delivery, audit logs, and operator workflow"])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    statuses = [
        DeviceStatus("greenhouse-a", "ok", "latest reading is recent and normal"),
        DeviceStatus("freezer-demo", "stale", "latest reading is 92.0s old"),
        DeviceStatus("pump-demo", "warning", "battery is below 20 percent"),
    ]
    report_path = Path("monitoring-report.example.md")
    write_status_report(report_path, statuses, rejected_count=2)
    print(report_path.read_text(encoding="utf-8"))
    report_path.unlink(missing_ok=True)
```

The report is deliberately Markdown. That makes it readable in a portfolio and easy to inspect in tests.

## ⚠️ Common Mistakes

- Sending real notifications from a beginner capstone.
- Treating alert delivery as just another `print` statement with credentials hidden nearby.
- Writing raw JSON events to public reports.
- Forgetting to explain simulation boundaries.
- Using labels that look like real locations, customer assets, serial numbers, or IP addresses.

## 💡 Reminder

Build alert decisions first. Add real alert delivery only when security, rate limiting, audit logging, and operational ownership are clear.

## 🧼 Clean-Code Lens

- Keep `build_alerts` pure and testable.
- Keep `write_status_report` focused on output formatting.
- Sanitize labels before writing public-facing text.
- Report counts and reasons instead of raw payloads.
- Include production gaps in the report so portfolio readers understand the boundary.

## 🧪 Practice Tasks

1. Add a report section that lists validation rejection reasons by count.
2. Add a `critical` severity for multiple stale devices, but keep delivery local.
3. Write a test that checks the report does not include a forbidden substring.
4. Add a portfolio README paragraph explaining why real alert delivery is out of scope.
5. Compare a raw event dump with a status report and list which one is safer to share.

## ✅ Knowledge Check

1. Why is alert decision logic separate from alert delivery?
2. Why should the report include a simulation boundary note?
3. What kind of information should not appear in a public IoT portfolio report?
4. Why is Markdown a reasonable report format for this capstone?
5. What production controls are needed before real alert delivery?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: pure logic, tests, delivery adapters, credentials
END

CHECK 2
BEGIN
  CONSIDER: honesty, portfolio trust, no hardware or network proof
END

CHECK 3
BEGIN
  CONSIDER: exact locations, real IDs, secrets, IPs, customer names
END

CHECK 4
BEGIN
  CONSIDER: readable, diffable, easy to test, portfolio-friendly
END

CHECK 5
BEGIN
  CONSIDER: auth, authorization, rate limits, auditing, operator workflow
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [NIST Privacy Framework](https://www.nist.gov/privacy-framework)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

## 🧭 Takeaways

- Reports should summarize status without exposing unnecessary data.
- Real alert delivery is a security and operations feature, not a casual add-on.
- Portfolio projects earn trust when they state boundaries clearly.
