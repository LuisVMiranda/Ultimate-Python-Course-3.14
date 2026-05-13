# Month 01: Web Mental Models

## 🎯 Month Goal

By the end of this month, learners can explain how a browser, API client, and Python program exchange requests and responses. They will build a local request/response explorer that parses URLs, handles simple HTTP-style inputs, validates JSON-like data, and reports clear status results without pretending to be a production web server.

## Required Prior Knowledge

- Core Python functions, dictionaries, lists, modules, files, and exceptions.
- Basic testing with `unittest`.
- Reading tracebacks and keeping examples small enough to debug.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Requests, responses, clients, servers | Explain the request/response loop in plain language. |
| 2 | URLs, paths, query strings | Parse web addresses into safe, meaningful parts. |
| 3 | Methods, status codes, headers | Choose appropriate request and response metadata. |
| 4 | JSON and local exploration tools | Build a request/response explorer with validation and tests. |

## Lessons

1. `01-web-requests-and-responses.md`
2. `02-urls-paths-and-query-strings.md`
3. `03-methods-status-codes-and-headers.md`
4. `04-json-and-api-shaped-data.md`
5. `05-local-http-explorer-with-the-standard-library.md`
6. `06-request-response-explorer-capstone.md`

## Capstone

Build a small request/response explorer that accepts a method, URL, optional headers, and optional JSON body. The tool should parse the URL, validate the method and body, classify the request, return a structured response summary, and include tests for normal and invalid inputs.

## Quality Gates

- Learner can explain client, server, request, response, method, path, query string, header, body, and status code.
- Learner can parse URLs with `urllib.parse` instead of manual string splitting.
- Learner can serialize and deserialize JSON with clear error handling.
- Learner can avoid treating `http.server` as production infrastructure.
- Learner can write tests for request parsing and response classification.
- Learner can identify privacy risks in logs, URLs, headers, and request bodies.

## Professional Habits

- Validate input at the boundary.
- Keep parsing, validation, and presentation in separate functions.
- Prefer explicit allowlists for methods and routes.
- Avoid logging secrets, tokens, passwords, full cookies, or private payloads.
- Use tests to lock down behavior before adding framework code later.
