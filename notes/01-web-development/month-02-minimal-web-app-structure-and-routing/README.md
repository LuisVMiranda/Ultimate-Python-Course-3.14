# Month 02: Minimal Web App Structure And Routing

## 🎯 Month Goal

By the end of this month, you will understand how a Python web app turns an HTTP request into routed application behavior, validated input, a response body, and local tests. You will build a small personal notes web app using standard-library pieces so the moving parts stay visible before later months introduce larger frameworks.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | App boundaries and request flow | Sketch a minimal web app with separate routing, handlers, storage, and rendering. |
| 2 | Routing and handlers | Match paths and methods to small Python functions. |
| 3 | Safe HTML responses and form-like data | Render simple HTML while escaping user content. |
| 4 | Local route tests and capstone integration | Test handlers without needing a live server for every check. |

## Lessons

1. `01-minimal-web-app-architecture.md`
2. `02-routing-paths-and-handlers.md`
3. `03-request-parsing-and-response-building.md`
4. `04-rendering-html-safely-with-templates.md`
5. `05-testing-routes-and-handlers-locally.md`
6. `06-personal-notes-web-app-capstone.md`

## Capstone

Build a local personal notes web app that can list notes, show a note, create a note from validated input, and return clear error responses. The project stays intentionally small, but it uses professional boundaries:

- route matching is separate from business rules;
- note storage is isolated behind functions;
- user text is escaped before HTML output;
- local tests cover route behavior and validation;
- the development server is treated as learning infrastructure, not production infrastructure.

## Quality Gates

- Learner can explain how a URL path becomes a handler call.
- Learner can add a route without editing unrelated code.
- Learner can validate request input before storing it.
- Learner can escape user-provided text before rendering HTML.
- Learner can test route and handler behavior without relying only on manual browser checks.

