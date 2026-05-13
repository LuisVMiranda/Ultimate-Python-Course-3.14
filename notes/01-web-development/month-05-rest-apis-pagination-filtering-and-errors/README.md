# Month 05: REST APIs, Pagination, Filtering, and Errors

## 🎯 Month Goal

Build a small public notes API that returns predictable JSON, uses resource-shaped routes, supports safe filtering and pagination, and reports errors in a client-friendly way.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | REST mental models and JSON representations | Describe resources, methods, status codes, and response bodies. |
| 2 | Resource routes and request handling | Design route handlers that separate HTTP concerns from business logic. |
| 3 | Pagination, filtering, and sorting | Return manageable result sets without leaking unsafe query behavior. |
| 4 | Error contracts, tests, and capstone integration | Build and test a public notes API with clear success and failure responses. |

## Lessons

1. `01-rest-resources-and-json-representations.md`
2. `02-resource-routes-methods-and-handlers.md`
3. `03-pagination-filtering-and-sorting.md`
4. `04-error-responses-and-api-contracts.md`
5. `05-testing-api-behavior-and-edge-cases.md`
6. `06-public-notes-api-capstone.md`

## Capstone

Create a standard-library-first public notes API that can list notes, show one note, create a note, filter by tag, paginate results, and return structured JSON errors. The project remains intentionally small, but the boundaries mirror real backend work: routes, request parsing, validation, repository functions, serializers, tests, and response helpers.

## Quality Gates

- Learner can explain the difference between a resource, a representation, and a route.
- Learner can return JSON with appropriate HTTP methods and status codes.
- Learner can paginate and filter without trusting raw query strings.
- Learner can design consistent error responses.
- Learner can test success paths, invalid input, missing resources, and edge cases.
