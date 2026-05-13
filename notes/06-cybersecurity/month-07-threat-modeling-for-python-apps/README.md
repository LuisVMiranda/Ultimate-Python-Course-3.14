# Month 07: Threat Modeling for Python Apps

## 🎯 Month Goal

By the end of this month, learners can explain threat modeling as a defensive design habit, map assets, actors, data flows, trust boundaries, and abuse cases for a Python application, and build a **threat model document** that turns security concerns into reviewable engineering work.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Threat modeling mindset and scope | Explain what can go wrong without drifting into unauthorized testing. |
| 2 | Assets, actors, abuse cases, and boundaries | Document what needs protection and where untrusted interaction begins. |
| 3 | Data flows, risks, controls, and prioritization | Convert diagrams and scenarios into ranked defensive work. |
| 4 | Evidence, reviews, tests, and capstone | Generate and validate a local threat model document. |

## 📚 Lessons

1. `01-threat-modeling-mental-models-and-defensive-scope.md`
2. `02-assets-actors-and-abuse-cases.md`
3. `03-data-flows-trust-boundaries-and-entry-points.md`
4. `04-risk-rating-controls-and-prioritization.md`
5. `05-writing-threat-model-documents-and-review-evidence.md`
6. `06-threat-model-document-capstone.md`

## 🧪 Capstone

Build a **threat model document** command-line tool that can:

- Read an approved local JSON description of a small Python application.
- Validate assets, actors, entry points, data flows, trust boundaries, and assumptions.
- Label STRIDE-style threat prompts without claiming proof of exploitation.
- Prioritize review items with transparent impact, likelihood, and confidence fields.
- Write JSON and Markdown threat-model documents for engineering review.
- Include `unittest` coverage for validation, risk scoring, redaction, report output, and incomplete model data.

## 🧼 Quality Gates

- Learner can distinguish threat modeling from penetration testing, vulnerability scanning, and incident response.
- Learner keeps all examples defensive, local, authorized, and documentation-focused.
- Learner treats system descriptions, data flows, user roles, secrets, logs, and generated reports as sensitive.
- Learner uses neutral language: possible threat, missing control, recommended review, evidence needed.
- Learner tests the document generator with deterministic local fixtures.

## 🔗 Core References

- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [OWASP Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)
- [OWASP Threat Modeling Process](https://owasp.org/www-community/Threat_Modeling_Process)
