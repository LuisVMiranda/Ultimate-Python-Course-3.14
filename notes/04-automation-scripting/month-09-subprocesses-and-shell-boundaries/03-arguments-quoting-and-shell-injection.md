# Arguments, Quoting, And Shell Injection

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain shell injection in plain language.
- Pass command arguments safely as a sequence.
- Use `shlex.split` for understanding tokenization, not as a security shortcut.
- Design allowlisted command templates.

## 🧠 Layman Explanation

Shell injection happens when text that should be treated as data is accidentally treated as command language. It is like writing a person's name on a work order, but the work order system reads part of the name as an instruction to do another job.

> Key mental model: user text is data; never let it become shell grammar by accident.

## 🌍 Why This Matters

Automation scripts often receive filenames, branch names, customer IDs, report types, or modes from people and files. Those values can contain spaces and punctuation. If code combines them into one shell string, characters such as `&`, `|`, `;`, `>`, and `$()` may change what runs.

Passing an argument list with `shell=False` tells Python where each argument begins and ends. That removes the shell from normal parsing and is the right default for beginner automation.

## 📚 Concept Walkthrough

| Pattern | Risk | Safer Habit |
|---|---|---|
| `"tool " + user_text` | User text may become command syntax | Use `["tool", user_text]` |
| `shell=True` by habit | Shell interprets special characters | Keep `shell=False` |
| Blocklisting bad characters | Easy to miss one | Allowlist known commands and modes |
| Logging full commands | May expose secrets and paths | Log sanitized summaries |
| Trusting copied terminal syntax | Shell-specific behavior leaks into Python | Translate intent into arguments |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


ALLOWED_ACTIONS = {
    "status": ("-m", "unittest", "-h"),
    "version": ("--version",),
}


@dataclass(frozen=True)
class SafeCommand:
    program: str
    args: tuple[str, ...]


def build_allowlisted_python_command(action: str, executable: str = "python") -> SafeCommand:
    clean_action = action.strip().lower()
    if clean_action not in ALLOWED_ACTIONS:
        raise ValueError("action is not allowlisted")
    if any(separator in executable for separator in ("\n", "\r")):
        raise ValueError("executable name cannot contain line breaks")
    return SafeCommand(program=executable, args=ALLOWED_ACTIONS[clean_action])


def command_for_display(command: SafeCommand) -> str:
    parts = [command.program, *command.args]
    return " ".join(part if part.isidentifier() else repr(part) for part in parts)


if __name__ == "__main__":
    command = build_allowlisted_python_command("status")
    print(command)
    print(command_for_display(command))
```

This code does not try to sanitize arbitrary shell text. It avoids the bigger problem by allowing only known actions that map to known argument templates.

## ⚠️ Common Mistakes

- Thinking quotes make a shell string safe in all cases.
- Using `shlex.split` on untrusted input and assuming the result is secure.
- Letting a user provide both the program and all arguments.
- Forgetting that Windows and POSIX shells have different syntax.
- Showing full command lines in reports when arguments may contain tokens.

## 💡 Reminder

Escaping is not the main safety strategy for beginner subprocess code. Avoid shell parsing whenever you can.

## 🧼 Clean-Code Lens

- Map user choices to internal allowlisted actions.
- Keep raw user text out of executable names.
- Store templates as tuples so they cannot be accidentally mutated.
- Make display strings separate from execution arguments.
- Review every `shell=True` as an exceptional case.

## 🧪 Practice Tasks

1. Add a third allowlisted action named `help`.
2. Reject executable names that contain path separators unless a trusted configuration supplied them.
3. Write a short review note explaining why `["git", "status"]` is safer than `"git status"`.
4. Create a report display string that hides arguments after a `--token` flag.

## ✅ Knowledge Check

1. What does shell injection mean?
2. Why is an argument list safer than one command string?
3. Why is `shlex.split` not a complete security control?
4. What is the difference between an allowlist and a blocklist?
5. Why should display strings be separate from execution arguments?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: data versus shell grammar, allowlist, tuple templates
  WATCH: shell=True, token leakage, OS-specific quoting
  REVIEW: separate display, execution, and validation
END
```

## 🔗 Resources

- [Official Python 3.14 `subprocess` security considerations](https://docs.python.org/3.14/library/subprocess.html#security-considerations)
- [Official Python 3.14 `shlex` documentation](https://docs.python.org/3.14/library/shlex.html)
- [Official Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)

## 🧭 Takeaways

- Shell injection is a trust-boundary bug, not just a quoting bug.
- Argument lists keep values separate from command language.
- Allowlists are usually clearer and safer than trying to clean arbitrary command text.
