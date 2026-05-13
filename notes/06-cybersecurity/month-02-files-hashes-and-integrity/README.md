# Month 02: Files, Hashes, and Integrity

## 🎯 Month Goal

By the end of this month, learners can explain how defenders use hashes and manifests to notice file changes without reading private file contents into reports. They will build a local **file integrity monitor** that creates a baseline, compares later snapshots, handles path boundaries safely, and writes reviewable evidence.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Integrity mindset, authorization, and file boundaries | Explain what a hash can and cannot prove. |
| 2 | Safe file discovery and streaming digests | Hash approved local files without unsafe traversal. |
| 3 | Manifests, baselines, and comparison reports | Store and compare structured integrity evidence. |
| 4 | Capstone design, tests, and review handoff | Build and test a beginner-safe integrity monitor. |

## 📚 Lessons

1. `01-integrity-mental-models-and-authorized-scope.md`
2. `02-safe-file-discovery-and-boundaries.md`
3. `03-hash-algorithms-and-streaming-digests.md`
4. `04-manifests-baselines-and-evidence.md`
5. `05-comparing-baselines-and-tamper-reports.md`
6. `06-file-integrity-monitor-capstone.md`

## 🧪 Capstone

Build a **file integrity monitor** command-line tool that can:

- Create a baseline manifest for approved files under one workspace.
- Store relative paths, sizes, and SHA-256 digests.
- Compare a later snapshot against that baseline.
- Report added, changed, deleted, and unchanged files.
- Refuse paths outside the workspace.
- Include `unittest` coverage for tamper cases and boundary checks.

## 🧼 Quality Gates

- Learner can explain that a hash detects changes but does not automatically identify who changed a file or whether the change is malicious.
- Learner chooses SHA-256 or stronger for integrity examples and avoids MD5/SHA1 for security decisions.
- Learner limits file discovery to an authorized local workspace.
- Learner writes manifests that expose evidence without dumping private file contents.
- Learner tests changed, missing, added, and out-of-scope file cases.

## 🔗 Core References

- [Python 3.14 `hashlib`](https://docs.python.org/3.14/library/hashlib.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [OWASP Path Traversal](https://owasp.org/www-community/attacks/Path_Traversal)

