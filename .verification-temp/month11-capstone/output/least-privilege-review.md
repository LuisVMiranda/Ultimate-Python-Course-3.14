# Least-Privilege Review

| Severity | Category | Message | Evidence |
|---|---|---|---|
| high | secrets | secret-like key found: DEPLOY_TOKEN | line 1: DEPLOY_TOKEN=ab...<redacted>...et |
| high | dependencies | unexpected package: helperlib | line 2 |
| medium | dependencies | dependency is not pinned: helperlib | line 2 |
| high | permissions | wildcard action is too broad | actions: * |
| medium | permissions | resource wildcard needs review | resources: * |
| low | evidence | missing evidence field: review_date | evidence.json |

Reminder: this report is local evidence, not a guarantee that live systems are secure.
