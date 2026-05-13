# Month 09: Tools And Content Pipelines

## 🎯 Month Goal

This month teaches learners how game teams turn ideas into reusable content. By the end, learners can define a level-data contract, validate editable content, serialize levels safely, test parser/editor behavior, and build a small level-data editor that supports fast iteration without trusting arbitrary files.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Pipeline mental models | Explain how source content becomes playable data. |
| 2 | Level contracts | Model tiles, dimensions, player starts, exits, and metadata. |
| 3 | Editor workflows | Apply commands, validate changes, and save only known-safe data. |
| 4 | Tests and capstone | Verify parser/serializer round trips and build a local level editor. |

## Lessons

1. `01-content-pipeline-mental-models.md`
2. `02-level-schemas-and-editor-data-models.md`
3. `03-parsing-validation-and-round-trip-serialization.md`
4. `04-terminal-level-editor-workflows.md`
5. `05-testing-editor-tools-and-invalid-content.md`
6. `06-level-data-editor-capstone.md`

## Capstone

Learners build a small standard-library level-data editor. The capstone loads a built-in starter level, applies validated edit commands, renders a text preview, serializes the level to JSON, reloads it, and verifies that the round trip preserves the same level contract.

## Quality Gates

- Learner can explain the difference between source content, generated content, and runtime content.
- Learner can design a level schema before writing editor commands.
- Learner can validate dimensions, tile symbols, player starts, exits, and file size boundaries.
- Learner can test parser, serializer, and editor edge cases without launching graphics.
- Learner can keep editor file writes inside an approved local project folder.
