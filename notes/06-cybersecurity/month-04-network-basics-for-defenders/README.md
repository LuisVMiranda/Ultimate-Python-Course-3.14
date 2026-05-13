# Month 04: Network Basics for Defenders

## 🎯 Month Goal

By the end of this month, learners can explain basic network evidence, classify approved local connection records, and build a **connection inventory report** that helps defenders review exposure without scanning systems or touching networks they do not own.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Network mental models, authorization, and scope | Explain what a connection record can and cannot prove. |
| 2 | IP addresses, hostnames, ports, and protocols | Classify endpoints with Python standard-library tools. |
| 3 | Local inventory parsing and bounded analysis | Read approved CSV fixtures into structured connection records. |
| 4 | Reporting, tests, and capstone polish | Build and test a privacy-aware connection inventory reporter. |

## 📚 Lessons

1. `01-network-defender-mental-models-authorization-and-scope.md`
2. `02-ip-addresses-hostnames-and-safe-classification.md`
3. `03-ports-protocols-and-connection-states.md`
4. `04-parsing-local-connection-inventory-fixtures.md`
5. `05-risk-labels-reports-and-review-language.md`
6. `06-connection-inventory-report-capstone.md`

## 🧪 Capstone

Build a **connection inventory report** command-line tool that can:

- Read approved local CSV fixture files.
- Parse service name, protocol, local endpoint, remote endpoint, connection state, owner, and purpose.
- Classify IP addresses with `ipaddress` without contacting those hosts.
- Label review items such as public listeners, unknown owners, unusual ports, and missing purpose notes.
- Write JSON and Markdown reports for a human reviewer.
- Include `unittest` coverage for parsing, classification, thresholds, report output, and malformed rows.

## 🧼 Quality Gates

- Learner can explain the difference between passive inventory review and active scanning.
- Learner keeps all examples inside authorized local fixture files.
- Learner handles hostnames, IP addresses, and owners as sensitive operational data.
- Learner uses explicit allowlists and review labels instead of dramatic verdicts.
- Learner tests malformed rows, private versus public addresses, unsupported protocols, and report output.

## 🔗 Core References

- [Python 3.14 `ipaddress`](https://docs.python.org/3.14/library/ipaddress.html)
- [Python 3.14 `socket`](https://docs.python.org/3.14/library/socket.html)
- [Python 3.14 `csv`](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [OWASP Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)
