# Secret Leak Prevention Report

## LEAK-1-1

- Kind: password
- Severity: critical
- Owner: app-team
- Location: settings.env:1
- Evidence: `PASSWORD= [REDACTED]`
- Next step: owner review, confirm whether value is live, then rotate or revoke if needed

## PERM-settings.env

- Kind: permission
- Severity: high
- Owner: app-team
- Location: settings.env
- Evidence: `settings.env mode -rw-rw-rw- allows broad read review`
- Next step: owner review for least privilege; do not auto-change permissions in this training tool
