# Month 03: Logs and Anomaly Analysis

## 🎯 Month Goal

By the end of this month, learners can read defensive authentication logs, protect sensitive evidence, and build a local **authentication log summarizer** that highlights suspicious patterns without spying on users or making unsupported accusations.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Log purpose, authorization, and privacy boundaries | Explain what logs can prove and what they cannot prove. |
| 2 | Safe log collection and parsing | Read approved local log files into structured records. |
| 3 | Anomaly rules and evidence summaries | Detect unusual patterns with simple, reviewable rules. |
| 4 | Capstone design, testing, and analyst handoff | Build and test an authentication log summarizer. |

## 📚 Lessons

1. `01-log-mental-models-authorization-and-privacy.md`
2. `02-safe-log-collection-and-redaction.md`
3. `03-parsing-authentication-events.md`
4. `04-anomaly-rules-thresholds-and-baselines.md`
5. `05-reports-evidence-and-analyst-handoffs.md`
6. `06-authentication-log-summarizer-capstone.md`

## 🧪 Capstone

Build an **authentication log summarizer** command-line tool that can:

- Read approved local authentication log fixtures.
- Parse timestamp, username, source IP address, event type, and reason fields.
- Redact sensitive tokens before writing evidence.
- Count failed logins by user and source.
- Flag reviewable anomalies such as repeated failures, many-user source probes, and failure spikes.
- Write JSON and Markdown summaries for a human analyst.
- Include `unittest` coverage for parsing, redaction, thresholds, and bounded file handling.

## 🧼 Quality Gates

- Learner can explain that a log anomaly is a review signal, not proof of an attack.
- Learner keeps log analysis inside authorized local files.
- Learner redacts secrets, tokens, and private notes before reporting.
- Learner uses explicit thresholds rather than hidden magic behavior.
- Learner tests malformed lines, empty files, threshold edges, and privacy-sensitive payloads.

## 🔗 Core References

- [Python 3.14 `logging`](https://docs.python.org/3.14/library/logging.html)
- [Python 3.14 `re`](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 `datetime`](https://docs.python.org/3.14/library/datetime.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
