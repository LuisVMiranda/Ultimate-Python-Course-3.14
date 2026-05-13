# Fictional Portfolio Review Helper Architecture Notes

- Audience: A technical interviewer reviewing a beginner Python portfolio project.
- Status: ready
- Purpose: Reviews fictional project summaries and writes local notes about evidence and limits.

## Components
- Input loader
- Validation rules
- Markdown renderer

## Data Flow
1. Read local fictional project facts.
2. Validate evidence, safety boundaries, and claim wording.
3. Write local Markdown notes for human review.

## Tradeoffs
- Local files are safer for practice but require manual sharing later.

## Failure Modes
- Missing safety boundary produces a review issue.

## Safety Boundary

Use fictional or sanitized project facts only.

## Next Steps
- Add more validation cases.
- Practice a spoken explanation.