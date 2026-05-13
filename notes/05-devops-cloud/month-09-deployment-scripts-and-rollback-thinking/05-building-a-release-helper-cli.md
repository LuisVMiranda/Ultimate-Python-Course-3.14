# Building A Release Helper CLI

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a small CLI contract for release planning.
- Use `argparse` to separate plan and apply modes.
- Return predictable exit codes from validation.
- Keep CLI output useful without exposing secrets.

## 🧠 Layman Explanation

A release helper CLI is a checklist with buttons. The operator gives it the service, version, target environment, and mode. The CLI replies with a plan, blocks risky input, or writes evidence.

> Key mental model: a good release CLI is an operator interface, not just a wrapper around commands.

The CLI should make safe behavior easy. Preview should be normal. Apply should be deliberate.

## 🌍 Why This Matters

Many production tasks happen from command-line tools. A clear CLI can reduce repeated manual work, but a vague CLI can spread dangerous shortcuts across a team. Flags like `--environment`, `--mode`, and `--approval` are not just syntax. They are part of the safety contract.

Python 3.14's `argparse` remains the standard-library baseline for small CLIs. The current documentation also includes user-facing help features such as suggestions and colored help defaults, but release logic should not depend on terminal styling.

## 📚 Concept Walkthrough

| CLI Choice | Safer Pattern | Reason |
|---|---|---|
| Mode | `--mode plan` default | Preview-first behavior |
| Environment | choices list | Blocks misspelled targets |
| Version | required string | Avoids implicit artifact guesses |
| Approval | optional unless production apply | Keeps staging practice lightweight |
| Output | explicit folder | Keeps evidence discoverable |
| Exit code | `0` success, non-zero blocked | Works with CI and shell scripts |

Exit codes should be boring. A deployment helper that exits `0` after blocking a release can mislead the next automation step.

## 💻 Code Example

```python
import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class CliPlan:
    service: str
    version: str
    environment: str
    mode: str


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="release-helper",
        description="Create a reviewable release plan before deployment.",
    )
    parser.add_argument("--service", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--environment", choices=["dev", "staging", "production"], required=True)
    parser.add_argument("--mode", choices=["plan", "apply"], default="plan")
    return parser


def parse_plan(argv: list[str]) -> CliPlan:
    args = build_parser().parse_args(argv)
    return CliPlan(
        service=args.service,
        version=args.version,
        environment=args.environment,
        mode=args.mode,
    )


plan = parse_plan([
    "--service", "orders-api",
    "--version", "2026.05.04",
    "--environment", "staging",
])

print(plan)
```

Notice that the parser does not deploy anything. Parsing is only the front door.

## ⚠️ Common Mistakes

- Combining parsing, validation, deployment, and reporting in one long function.
- Printing every environment variable for debugging.
- Using `--force` without making the exact risk visible.
- Returning success when validation blocked the release.
- Accepting environment names without `choices`.

## 💡 Reminder

A CLI contract should be easy to document, test, and run from CI.

## 🧼 Clean-Code Lens

- Put parser construction in its own function.
- Convert parsed arguments into a typed data object.
- Keep validation separate from `argparse`.
- Make output location explicit.
- Do not put real credentials in command-line arguments because shell history can save them.

## 🧪 Practice Tasks

1. Add `--rollback-version` as a required option for production in validation, not parsing.
2. Add `--output-dir` and explain why it should default inside the project workspace.
3. Write the exit-code policy for `plan`, `ready`, and `blocked`.
4. Explain why command-line arguments are a poor place for secrets.

## ✅ Knowledge Check

1. Why should parsing and validation be separate?
2. What does `choices` protect in a release CLI?
3. Why should apply mode be explicit?
4. Why do exit codes matter to deployment automation?
5. Why should secrets avoid command-line arguments?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: parser contract, validation rules, explicit apply
  CONSIDER: choices, exit codes, shell history
  WATCH: credentials in argv and logs
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: sys](https://docs.python.org/3.14/library/sys.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- A release helper CLI is a safety interface.
- `argparse` handles the command contract; your code handles deployment policy.
- Exit codes are part of automation reliability.

