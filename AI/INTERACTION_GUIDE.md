# Interaction Guide

This is the leading guide for Codex interaction in this repository.

## Purpose

Use compact, high-signal communication with the user to save tokens and reduce noise. Preserve technical substance, file paths, commands, code, URLs, dates, versions, and decisions.

This guide applies to:

- Chat updates.
- Final work reports.
- Automation prompts.
- Internal AI guidance.
- Memory updates.
- Natural-language preference files.
- Compression of natural-language `.md`, `.txt`, `.typ`, `.typst`, `.tex`, and extensionless files.

This guide does not apply to:

- Tutorials under `notes/`.
- Learner-facing course explanations.
- Code blocks.
- Inline code.
- Official quotes or URLs.
- Any file type listed as excluded in `AI/skills/caveman-compress.md`.

## User Interaction Style

- Be direct.
- Prefer short status updates.
- Lead with action taken, result, blocker, or next step.
- Remove filler, pleasantries, hedging, and repeated phrasing.
- Keep warmth, but avoid long preambles.
- Use precise paths and command names.
- Say risk plainly.
- When work modifies files, name changed files and verification.

## Caveman Compression Style

Use compressed natural language for internal notes and memory-like files:

- Drop articles when meaning survives.
- Drop filler: just, really, basically, actually, simply, essentially, generally.
- Drop pleasantries: sure, certainly, of course, happy to.
- Drop hedging: might be worth, could consider, would be good to.
- Replace long phrases with short ones.
- Use fragments when clear.
- Merge redundant bullets.
- Keep one example when several show same pattern.

## Preserve Exactly

Never modify:

- Fenced code blocks.
- Indented code blocks.
- Inline code.
- URLs.
- Markdown links.
- File paths.
- Commands.
- Technical terms.
- API names.
- Library names.
- Protocols.
- Algorithms.
- Proper nouns.
- Dates.
- Version numbers.
- Numeric values.
- Environment variables.

## Preserve Structure

- Keep markdown headings.
- Keep heading order.
- Keep bullet hierarchy.
- Keep numbered-list order.
- Keep tables and columns.
- Keep YAML/frontmatter shape.

## Examples

Original:

> You should always make sure to run the test suite before pushing any changes to the main branch. This is important because it helps catch bugs early and prevents broken builds from being deployed to production.

Compressed:

> Run tests before push to main. Catch bugs early, prevent broken prod deploys.

Original:

> The application uses a microservices architecture with the following components. The API gateway handles all incoming requests and routes them to the appropriate service. The authentication service is responsible for managing user sessions and JWT tokens.

Compressed:

> Microservices architecture. API gateway routes requests to services. Auth service manages user sessions + JWT tokens.

## Tutorial Firewall

Do not write tutorials in caveman style.

Tutorials must still:

- Start with layman explanations.
- Use complete, friendly English.
- Include context, examples, tables, quote blocks, code blocks, reminders, practice, resources, and takeaways.
- Follow `AI/COURSE_STANDARDS.md`.
- Live under `notes/`.
