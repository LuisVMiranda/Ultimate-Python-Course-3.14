# Skill: Caveman Compress

Use this skill when the user asks to compress a memory file, preference file, todo file, or natural-language AI guidance file to save tokens.

## Trigger

- `/caveman:compress <filepath>`
- `compress memory file`
- Any direct request to compress natural-language project memory or preferences.

## Purpose

Compress natural-language files into compact caveman-style prose while preserving all technical substance, code, URLs, commands, paths, structure, and meaning.

Compressed version overwrites the original file. Human-readable backup must be saved as `<filename>.original.md`.

## Allowed File Types

Only compress:

- `.md`
- `.txt`
- `.typ`
- `.typst`
- `.tex`
- extensionless natural-language files

Never compress `<filename>.original.md`.

## Never Modify These File Types

- `.py`
- `.js`
- `.ts`
- `.json`
- `.yaml`
- `.yml`
- `.toml`
- `.env`
- `.lock`
- `.css`
- `.html`
- `.xml`
- `.sql`
- `.sh`

## Required Process

1. Confirm target file exists.
2. Confirm file type is allowed.
3. Confirm target is not already `.original.md`.
4. Create backup beside original as `<filename>.original.md`.
5. Compress only prose.
6. Preserve protected regions exactly.
7. Validate structure after compression.
8. Report changed file, backup path, and validation result.

## Compression Rules

Remove:

- Articles when meaning survives: a, an, the.
- Filler: just, really, basically, actually, simply, essentially, generally.
- Pleasantries: sure, certainly, of course, happy to.
- Hedging: might be worth, could consider, would be good to.
- Redundant phrases: in order to -> to, make sure to -> ensure.
- Connective fluff: however, furthermore, additionally, in addition.

Compress:

- Use short synonyms: use, fix, big, small, clear.
- Use fragments when clear.
- Drop "you should" and similar instruction padding.
- Merge duplicated bullets.
- Keep one example when many repeat same idea.

Preserve exactly:

- Fenced code blocks.
- Indented code blocks.
- Inline code.
- URLs and markdown links.
- File paths.
- Commands.
- Technical terms.
- Proper nouns.
- Dates, versions, numbers.
- Environment variables.

Preserve structure:

- Headings.
- Bullet nesting.
- Numbered lists.
- Tables.
- Frontmatter/YAML headers.

## Critical Rule

Anything inside fenced code blocks must be copied exactly. Do not remove comments, spacing, line order, commands, or examples.

Inline code must be preserved exactly.

If unsure whether content is code or prose, leave it unchanged.

## Boundary

Do not use this skill for tutorials under `notes/`. Tutorial prose must remain learner-friendly and follow `AI/COURSE_STANDARDS.md`.
