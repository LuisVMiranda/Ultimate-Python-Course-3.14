# Month 09: LLM Prompting, Structured Outputs, And Evaluation

## 🎯 Month Goal

By the end of this month, you will be able to design bounded LLM prompts, request structured outputs, validate model-like responses, evaluate assistant behavior with a small test set, and build a task-specific assistant prototype that is safe enough to explain in a portfolio.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | LLM mental models and prompt boundaries | Explain what prompts can and cannot control |
| 2 | Prompt injection, privacy, and structured outputs | Design safer prompt contracts and response schemas |
| 3 | Evaluation, rubrics, and failure review | Measure assistant behavior with realistic cases |
| 4 | Capstone integration | Deliver a bounded support-ticket assistant prototype |

## Lessons

1. `01-llms-as-probabilistic-assistants.md`
2. `02-prompt-design-and-injection-boundaries.md`
3. `03-structured-outputs-and-schema-validation.md`
4. `04-evaluating-llm-responses-with-rubrics.md`
5. `05-operational-safety-cost-and-privacy.md`
6. `06-task-specific-assistant-capstone.md`

## Capstone

Build a task-specific support-ticket assistant prototype. The assistant receives synthetic ticket text, classifies the likely issue type, recommends a safe next action, returns a structured JSON-like record, and is evaluated against a small test set. The project must keep raw private text out of public reports, treat prompt injection as hostile input, validate every response shape, and document known failure modes.

## Quality Gates

- Learner can explain why an LLM response is generated text, not verified truth.
- Learner can separate system instructions, developer constraints, user input, and retrieved context.
- Learner can request structured output and still validate the returned data.
- Learner can build a small evaluation set with expected behaviors and failure notes.
- Learner can describe privacy, cost, latency, prompt-injection, and misuse limits before claiming an assistant is useful.
