# Month 09: Subprocesses And Shell Boundaries

## 🎯 Month Goal

By the end of this month, you will be able to run external programs from Python without treating the shell as a magic text box. You will build a safe wrapper script that validates commands, passes arguments as lists, controls working directories and environment variables, limits runtime and output, records evidence, and uses fake runners in tests.

This month is intentionally cautious. Subprocess automation can save hours, but it can also delete files, leak secrets, hang a scheduled job, or let user input become a command. Professional automation treats every process launch as a reviewed boundary.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Process and shell mental models | Explain what Python starts, what the shell changes, and why argument lists matter. |
| 2 | `subprocess.run` and command validation | Run controlled commands with timeouts, captured output, and clear exit handling. |
| 3 | Environment, working directories, and output limits | Protect secrets, paths, logs, and long-running child processes. |
| 4 | Capstone wrapper design | Build and test a safe command wrapper with fake and real runner boundaries. |

## Lessons

1. `01-processes-shells-and-command-boundaries.md`
2. `02-running-controlled-commands-with-subprocess-run.md`
3. `03-arguments-quoting-and-shell-injection.md`
4. `04-environments-working-directories-and-secrets.md`
5. `05-timeouts-output-limits-and-exit-codes.md`
6. `06-safe-wrapper-script-capstone.md`

## Capstone

Build a tested safe wrapper script for team automation. The tool will:

- accept a small allowlist of approved command templates;
- pass arguments as sequences instead of shell strings;
- validate paths and workspace boundaries;
- use explicit timeouts and output limits;
- redact sensitive environment variable names and values from reports;
- classify success, failure, timeout, and blocked command attempts;
- write JSON evidence for review;
- test behavior with a fake command runner before using real subprocesses.

## Quality Gates

- Learner can explain the difference between a process, command arguments, and a shell.
- Learner can use `subprocess.run` with `shell=False`, `timeout`, `capture_output`, and `text`.
- Learner can identify command injection, unsafe path handling, secret leakage, and unbounded output risks.
- Learner can design fake runners for subprocess tests.
- Learner can review exit codes and logs without exposing private data.
- Learner can write pointer-only answer keys and avoid full beginner solutions.
