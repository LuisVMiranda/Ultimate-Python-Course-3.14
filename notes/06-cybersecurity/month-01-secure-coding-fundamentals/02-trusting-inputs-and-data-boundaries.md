# 02 - Trusting Inputs and Data Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why input is untrusted until checked.
- Identify common Python input sources.
- Separate syntactic validation from semantic validation.
- Build a small input risk classifier.
- Describe why security checks should happen before business logic.

## 🧠 Layman Explanation

Input is anything your program receives from outside its own trusted code. It is like a package left at your front desk. Most packages are normal, but you still check the label, size, sender, and destination before carrying it into a restricted room.

Python programs receive "packages" from command-line arguments, forms, files, environment variables, APIs, logs, and copied text. A secure program checks the package before trusting it.

> Mental model: input is not bad by default, but it is unknown until your program proves enough about it.

## 🌍 Why This Matters

Most security bugs start when data crosses a boundary. A web form becomes a database query. A filename becomes a path. A username becomes a log line. A config value becomes a shell command. The dangerous moment is not receiving the text; it is using the text in a powerful place without checks.

## 📚 Concept Walkthrough

| Source | Example | Risk Question |
|---|---|---|
| CLI argument | `--report ../../secrets.txt` | Could this escape a folder? |
| Form field | `<script>alert(1)</script>` | Could this be rendered later? |
| CSV row | `amount=999999999999` | Is the value valid for the business rule? |
| Environment variable | `MODE=debug` | Could it weaken behavior? |
| API payload | `role=admin` | Is the caller allowed to set it? |

Syntactic validation asks, "Does this have the right shape?" Semantic validation asks, "Does this make sense for this business case?"

## 💻 Code Example

```python
from dataclasses import dataclass


SENSITIVE_WORDS = {"password", "token", "secret", "key"}
POWERFUL_USES = {"path", "shell", "database", "html", "auth"}


@dataclass(frozen=True)
class InputCandidate:
    name: str
    source: str
    intended_use: str
    sample_value: str


def classify_input(candidate: InputCandidate) -> list[str]:
    findings: list[str] = []
    lowered_name = candidate.name.lower()
    lowered_value = candidate.sample_value.lower()

    if candidate.source in {"user", "file", "api", "environment"}:
        findings.append("Treat as untrusted until validated.")

    if candidate.intended_use in POWERFUL_USES:
        findings.append(f"High-care use: {candidate.intended_use}.")

    if any(word in lowered_name or word in lowered_value for word in SENSITIVE_WORDS):
        findings.append("Sensitive-looking data: redact in logs and reports.")

    if len(candidate.sample_value) > 80:
        findings.append("Add a length limit before processing.")

    if not findings:
        findings.append("Low obvious risk, still document expected format.")

    return findings


def main() -> None:
    fields = [
        InputCandidate("report_name", "user", "path", "../secret.txt"),
        InputCandidate("display_name", "user", "html", "Mira <admin>"),
        InputCandidate("page_size", "api", "database", "100"),
    ]
    for field in fields:
        print(field.name)
        for finding in classify_input(field):
            print(f"  - {finding}")


if __name__ == "__main__":
    main()
```

Notice that the classifier does not try to fix everything. Its job is to make risk visible early.

## ⚠️ Common Mistakes

| Mistake | Problem | Better Approach |
|---|---|---|
| Checking only for one bad word | Attack patterns change | Define allowed shapes |
| Trusting internal files completely | Files can be stale or edited | Validate file contents too |
| Logging raw input | Secrets and private data leak | Log summaries or redacted values |
| Validating after action | Damage may already be done | Validate before risky use |
| Confusing type hints with validation | Hints do not stop bad runtime data | Convert and check explicitly |

## 💡 Reminder

Every input should have a source, expected shape, allowed size, and intended use.

## 🧼 Clean-Code Lens

- Keep input classification separate from business logic.
- Store risk findings as data.
- Use clear names like `source`, `intended_use`, and `sample_value`.
- Avoid hidden global decisions that reviewers cannot see.
- Make sensitive-data handling visible in the code path.

## 🧪 Practice Tasks

1. List five inputs in a small app you might build.
2. For each input, write its source and intended use.
3. Mark which ones are high-care because they affect files, HTML, auth, database, or shell behavior.
4. Add one semantic rule for a field such as age, quantity, role, or due date.

## ✅ Knowledge Check

1. Why is user input considered untrusted?
2. What is a trust boundary?
3. How is syntactic validation different from semantic validation?
4. Why is `intended_use` important when judging risk?
5. Why is logging raw input dangerous?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: source, shape, size, intended use, sensitive data
  WATCH: files, HTML, auth, database, shell
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: unknown data, boundary crossing, shape vs meaning, powerful sink, redaction
END
```

## 🔗 Resources

- [Python 3.14 Tutorial: Input and Output](https://docs.python.org/3.14/tutorial/inputoutput.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `csv`](https://docs.python.org/3.14/library/csv.html)
- [OWASP Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)

## 🧭 Takeaways

- Input is unknown until checked.
- Risk depends on both source and intended use.
- Validation should happen before powerful actions.
- Type hints help readers but do not replace runtime checks.
- Redaction is part of input handling, not an afterthought.
