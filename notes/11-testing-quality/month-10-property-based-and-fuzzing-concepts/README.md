# Month 10: Property-Based And Fuzzing Concepts

## 🎯 Month Goal

By the end of this month, you will be able to test input-heavy Python code by describing general rules, generating many safe examples, and turning discovered edge cases into readable regression tests.

Month 09 taught you how teams run checks automatically. Month 10 teaches you how to make those checks more curious without becoming chaotic: properties, generated inputs, seeded randomness, shrinking, and local fuzz-style robustness checks.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Properties and generated examples | Explain what should always remain true. |
| 2 | Hypothesis strategies and shrinking | Generate realistic values and read minimal failing cases. |
| 3 | Fuzz-style robustness checks | Stress local parsers and validators without touching live systems. |
| 4 | Capstone | Build input robustness tests for a fictional support-ticket intake module. |

## Lessons

1. `01-properties-instead-of-only-examples.md`
2. `02-generating-inputs-with-hypothesis-strategies.md`
3. `03-shrinking-and-debugging-generated-failures.md`
4. `04-fuzzing-concepts-with-local-safe-inputs.md`
5. `05-randomness-reproducibility-and-test-budgets.md`
6. `06-input-robustness-tests-capstone.md`

## Capstone

Build a local input-robustness test harness for a fictional support-ticket intake module. The capstone validates generated ticket titles, priorities, tags, and customer notes without calling networks, reading private files, using real customer data, or attacking external targets.

## Quality Gates

- Learner can explain a property in plain language.
- Learner can choose generated input ranges that match the real domain.
- Learner can read a minimal failing example without panic.
- Learner can keep fuzz-style checks local, legal, and deterministic enough to debug.
- Learner can balance generated test volume with runtime cost.
- Learner can preserve discovered edge cases as named regression tests.
