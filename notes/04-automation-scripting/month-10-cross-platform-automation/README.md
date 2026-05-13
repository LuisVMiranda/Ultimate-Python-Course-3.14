# Month 10: Cross-Platform Automation

## 🎯 Month Goal

By the end of this month, you will be able to write automation that behaves predictably on Windows and Linux without hiding platform differences or hard-coding one machine's habits. You will build a Windows/Linux compatible utility that validates paths, discovers environment details, chooses safe per-platform defaults, writes portable reports, and tests platform branches with simulated facts.

Cross-platform automation is not about pretending every operating system is the same. It is about making differences explicit, tested, and boring.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Platform mental models | Explain path, newline, executable, and environment differences. |
| 2 | Portable paths and configuration | Build tools around `pathlib`, `os`, `platform`, and explicit defaults. |
| 3 | Feature detection and tests | Test platform branches without depending on the current machine. |
| 4 | Capstone utility | Build a portable workspace inspector with JSON evidence. |

## Lessons

1. `01-cross-platform-automation-mental-models.md`
2. `02-portable-paths-separators-and-line-endings.md`
3. `03-environment-configuration-and-tool-discovery.md`
4. `04-platform-branches-and-feature-detection.md`
5. `05-testing-cross-platform-behavior.md`
6. `06-windows-linux-compatible-utility-capstone.md`

## Capstone

Build a tested workspace inspector utility that works the same way on Windows and Linux. The tool will:

- validate that a requested workspace exists;
- use `pathlib` instead of manually assembling paths;
- collect safe platform facts without exposing full private machine details;
- avoid shell-specific commands;
- choose cache/output folders explicitly;
- write JSON reports with stable newlines and UTF-8 encoding;
- test Windows and Linux branches through injected platform facts;
- keep filesystem scans bounded enough for regular automation.

## Quality Gates

- Learner can explain why cross-platform scripts fail on paths, shell assumptions, encodings, line endings, and executable discovery.
- Learner can use `pathlib.Path`, `platform.system()`, `os.environ`, `sys.executable`, and `shutil.which()` responsibly.
- Learner can separate platform facts from business logic.
- Learner can test Windows and Linux behavior without owning both machines.
- Learner can write portable reports without leaking private local paths unnecessarily.
- Learner can keep answer keys pointer-only and avoid full beginner solutions.
