# Month 05: Mocks And External Boundaries

## 🎯 Month Goal

By the end of this month, you will be able to test code that talks to outside systems without calling those systems during the test run.

Month 04 tested files and CLIs. Month 05 moves to another common professional boundary: APIs, services, clocks, environment values, and collaborators that your program depends on but should not control directly.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Test doubles and boundaries | Explain fakes, stubs, mocks, and why external calls need isolation. |
| 2 | Mock objects and patching | Use `unittest.mock` for behavior-focused assertions without over-mocking. |
| 3 | API and failure boundaries | Test network-shaped code with fake transports, timeout paths, and redacted errors. |
| 4 | Capstone | Build a mocked API client test suite with deterministic success and failure tests. |

## Lessons

1. `01-test-doubles-mocks-and-boundary-thinking.md`
2. `02-mocking-collaborators-with-unittest-mock.md`
3. `03-patching-where-code-looks-up-a-name.md`
4. `04-testing-api-boundaries-with-fake-transports.md`
5. `05-testing-failures-retries-and-redaction.md`
6. `06-mocked-api-client-capstone.md`

## Capstone

Build a tested support-ticket API client that never reaches the network during tests. The capstone injects a transport object, builds requests safely, parses JSON responses, handles timeout and server failure paths, redacts sensitive tokens from messages, and uses mocks only where interaction assertions add value.

## Quality Gates

- Learner can explain when to use a fake, stub, mock, or patch.
- Learner can test external boundaries without live network calls.
- Learner can assert collaborator calls without locking tests to implementation noise.
- Learner can test timeout, retry, and error behavior deterministically.
- Learner can keep secrets, tokens, URLs, and private payloads out of failure output.
- Learner can review a test suite for over-mocking and missing behavior checks.
