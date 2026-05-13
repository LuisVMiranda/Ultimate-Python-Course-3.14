# Month 04: Testing Files, CLIs, And Edge Cases

## 🎯 Month Goal

By the end of this month, you will be able to test Python programs that read files, write files, accept command-line arguments, and handle edge cases without touching real user data or depending on one developer's machine.

Month 01 built the testing habit. Month 02 introduced `unittest`. Month 03 introduced pytest-style organization. Month 04 applies those skills to file and CLI boundaries, where many beginner programs become risky if they are not tested carefully.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | File input boundaries | Test parsers, missing files, bad rows, and safe fixture data. |
| 2 | File output boundaries | Test dry-runs, overwrite rules, generated reports, and cleanup expectations. |
| 3 | CLI boundaries | Test argument parsing and command behavior without shell execution. |
| 4 | Edge-case integration | Build a tested file organizer with safe path handling and predictable output. |

## Lessons

1. `01-testing-file-inputs-and-parsers.md`
2. `02-testing-file-outputs-dry-runs-and-overwrites.md`
3. `03-testing-command-line-interfaces-without-shell-surprises.md`
4. `04-testing-edge-cases-and-path-boundaries.md`
5. `05-integration-style-tests-for-file-workflows.md`
6. `06-tested-file-organizer-capstone.md`

## Capstone

Build a tested file organizer for a fictional downloads folder. The capstone scans a supplied folder, plans moves by file extension, skips unsafe names, defaults to dry-run mode, avoids overwriting existing files, prints a concise summary, and includes pytest tests for normal cases and edge cases.

## Quality Gates

- Learner can explain why file and CLI tests need temporary fixtures.
- Learner can test file input without using personal folders.
- Learner can test file output without accidental overwrites.
- Learner can test CLI behavior by calling Python functions directly.
- Learner can name common path, filename, and extension edge cases.
- Learner can build a small integration-style test that verifies a real workflow safely.
