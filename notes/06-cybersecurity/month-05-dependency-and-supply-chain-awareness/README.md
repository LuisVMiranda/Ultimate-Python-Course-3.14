# Month 05: Dependency and Supply-Chain Awareness

## 🎯 Month Goal

By the end of this month, learners can explain how Python dependencies enter a project, read dependency metadata safely, identify review-worthy supply-chain signals, and build a **dependency risk reporter** that produces neutral evidence for a human reviewer.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Supply-chain mental models and authorized scope | Explain dependency risk without exaggerating or attacking packages. |
| 2 | Requirements, `pyproject.toml`, and package metadata | Read approved local dependency files with Python standard-library tools. |
| 3 | Pins, lockfiles, hashes, and reproducibility | Label drift and repeatability issues in fixture data. |
| 4 | Name-confusion signals, reporting, and capstone polish | Build and test a dependency risk reporter with neutral findings. |

## 📚 Lessons

1. `01-supply-chain-mental-models-and-authorized-scope.md`
2. `02-reading-requirements-and-pyproject-metadata.md`
3. `03-version-pins-lockfiles-and-reproducibility.md`
4. `04-package-name-confusion-and-trust-signals.md`
5. `05-risk-reports-review-language-and-remediation.md`
6. `06-dependency-risk-reporter-capstone.md`

## 🧪 Capstone

Build a **dependency risk reporter** command-line tool that can:

- Read approved local `requirements.txt` and `pyproject.toml` fixtures.
- Parse package names, version specifiers, direct references, and optional dependency groups.
- Label review items such as unpinned dependencies, broad ranges, direct URLs, editable installs, suspicious name similarity, and missing Python-version policy.
- Write JSON and Markdown reports for a reviewer.
- Include `unittest` coverage for parsing, normalization, name-confusion heuristics, report output, and malformed files.

## 🧼 Quality Gates

- Learner can explain dependency, transitive dependency, lockfile, provenance, and typosquatting in beginner-friendly language.
- Learner keeps examples local and does not query public package indexes from lesson code.
- Learner uses review labels, evidence, and next steps rather than declaring packages malicious.
- Learner treats package names, private index names, internal project names, direct URLs, and reports as sensitive engineering data.
- Learner tests parser failures, unpinned requirements, direct references, broad specifiers, and generated report files.

## 🔗 Core References

- [Python 3.14 `tomllib`](https://docs.python.org/3.14/library/tomllib.html)
- [Python 3.14 `importlib.metadata`](https://docs.python.org/3.14/library/importlib.metadata.html)
- [Python 3.14 `venv`](https://docs.python.org/3.14/library/venv.html)
- [Python 3.14 `hashlib`](https://docs.python.org/3.14/library/hashlib.html)
- [Python Packaging User Guide: dependency specifiers](https://packaging.python.org/en/latest/specifications/dependency-specifiers/)
- [Python Packaging User Guide: `pyproject.toml` specification](https://packaging.python.org/en/latest/specifications/pyproject-toml/)
- [pip documentation: `pip inspect`](https://pip.pypa.io/en/stable/cli/pip_inspect/)
- [OWASP CI/CD Security Risks: Dependency Chain Abuse](https://owasp.org/www-project-top-10-ci-cd-security-risks/CICD-SEC-03-Dependency-Chain-Abuse)
