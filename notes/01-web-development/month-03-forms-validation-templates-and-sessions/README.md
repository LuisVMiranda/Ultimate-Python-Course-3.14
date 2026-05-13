# Month 03: Forms, Validation, Templates, And Sessions

## 🎯 Month Goal

By the end of this month, you will be able to build a small local web application that accepts form input, validates it before storage, renders safe HTML pages, remembers a short user session, and proves the most important behavior with tests. The capstone is a job application tracker: a practical portfolio project that models the same boundaries used in larger backend systems.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Forms and request bodies | Parse submitted fields without trusting them. |
| 2 | Validation and error messages | Reject bad job-application data clearly and safely. |
| 3 | Templates and session state | Render reusable pages and use signed session identifiers. |
| 4 | Integration and tests | Build the job tracker capstone with route, validation, rendering, and session checks. |

## Lessons

1. `01-html-forms-and-post-bodies.md`
2. `02-validation-boundaries-and-error-messages.md`
3. `03-template-layouts-and-safe-rendering.md`
4. `04-session-cookies-and-flash-messages.md`
5. `05-testing-form-and-session-workflows.md`
6. `06-job-application-tracker-capstone.md`

## Capstone

Build a local job application tracker that can list applications, show a form, validate submissions, store accepted records, show safe confirmation messages, and remember a temporary flash message after redirects.

Professional boundaries matter more than visual complexity:

- form parsing is separate from validation;
- validation errors are user-friendly but do not leak internals;
- templates escape user-controlled values;
- session identifiers are random, signed, and short-lived for local learning;
- tests cover success, failure, and session-related behavior.

## Quality Gates

- Learner can explain why form fields are untrusted input.
- Learner can validate required fields, allowed values, date-like text, and length limits.
- Learner can render reusable HTML without inserting raw user text.
- Learner can describe what cookies can and cannot safely store.
- Learner can test a form workflow without relying only on manual browser clicks.
