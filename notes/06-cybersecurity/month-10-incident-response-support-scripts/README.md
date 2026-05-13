# Month 10: Incident Response Support Scripts

## 🎯 Month Goal

By the end of this month, learners can explain how Python supports defensive incident response, collect approved local evidence without changing the original files, preserve basic chain-of-custody notes, redact sensitive values, and build a **triage collection toolkit** that produces safe JSON and Markdown handoff reports.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Incident response scope and authorization | Explain what a support script may collect and what requires approval. |
| 2 | Evidence records and safe collection | Hash, copy, and describe approved local fixture files without mutating originals. |
| 3 | Timelines, notes, privacy, and redaction | Convert fixture events into reviewable timelines with sensitive values removed. |
| 4 | Handoff reports, tests, and capstone | Build a tested triage collection toolkit for local training scenarios. |

## 📚 Lessons

1. `01-incident-response-mental-models-and-authorized-scope.md`
2. `02-triage-scope-evidence-and-chain-of-custody.md`
3. `03-safe-local-evidence-collection-with-path-boundaries.md`
4. `04-timelines-hashes-and-observation-notes.md`
5. `05-privacy-redaction-and-handoff-reports.md`
6. `06-triage-collection-toolkit-capstone.md`

## 🧪 Capstone

Build a **triage collection toolkit** command-line tool that can:

- Read a local incident plan fixture.
- Validate authorization, owner, collection root, and output root.
- Collect only approved local files inside the training workspace.
- Enforce suffix allowlists, skip directories, and file-size limits.
- Copy evidence into a bundle without modifying source files.
- Record SHA-256 hashes, byte sizes, timestamps, labels, and observer notes.
- Redact tokens, email addresses, and private IP addresses from report text.
- Generate JSON and Markdown handoff reports.
- Include `unittest` coverage for boundaries, collection rules, hashing, redaction, sorting, and report output.

## 🧼 Quality Gates

- Learner can distinguish defensive incident support from unauthorized investigation, surveillance, or evidence tampering.
- Learner explains why original evidence should be preserved and why scripts should prefer copy-and-report behavior.
- Learner uses SHA-256 hashes for integrity notes and avoids weak hash algorithms for security evidence.
- Learner redacts personal data, tokens, internal hostnames, and private IPs before broad handoff.
- Learner tests the toolkit with deterministic local fixtures instead of real incidents or live systems.

## 🔗 Core References

- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `hashlib`](https://docs.python.org/3.14/library/hashlib.html)
- [Python 3.14 `shutil`](https://docs.python.org/3.14/library/shutil.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `datetime`](https://docs.python.org/3.14/library/datetime.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [NIST SP 800-61 Rev. 2: Computer Security Incident Handling Guide](https://csrc.nist.gov/pubs/sp/800/61/r2/final)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
