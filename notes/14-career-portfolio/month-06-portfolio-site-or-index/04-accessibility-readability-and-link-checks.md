# 04 - Accessibility, Readability, and Link Checks

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain accessibility in plain language.
- Check a portfolio draft for readable headings and link labels.
- Detect missing image descriptions in simple HTML snippets.
- Keep validation local and deterministic.
- Describe why accessibility is a professional habit, not decoration.

## 🧠 Layman Explanation

Accessibility means more people can use what you made. Readability means they can understand it without fighting the page.

For a beginner portfolio, this starts with simple habits: clear headings, descriptive links, useful image descriptions, and text that does not hide important limits.

> Mental model: a portfolio that is hard to read makes the project evidence harder to trust.

## 🌍 Why This Matters

A junior developer does not need to be an accessibility expert on day one, but they should care about users. A homepage with "click here" links, missing image descriptions, and confusing headings tells reviewers that polish stopped at appearance.

| Check | Better Habit | Why It Helps |
|---|---|---|
| Heading order | Clear section names | Readers can scan |
| Link label | "Read Learning Log README" | Destination is understandable |
| Image text | Short useful `alt` description | Non-visual readers get context |
| Status text | "Ready for feedback" | Avoids misleading finality |

## 📚 Concept Walkthrough

| Term | Meaning | Portfolio Use |
|---|---|---|
| Accessibility | Designing so more people can use the page | Clear structure and descriptions |
| Link label | Visible text for a link | Should make sense alone |
| Alt text | Description for an image | Explains meaningful images |
| Readability | How easily someone understands content | Short, specific copy |

This lesson uses simple text checks. Real web accessibility also includes color contrast, keyboard behavior, semantic HTML, and assistive technology testing.

## 💻 Code Example

This example checks a small HTML draft for common beginner issues.

```python
import re


WEAK_LINK_LABELS = {"click here", "here", "link", "more"}


def find_link_labels(html_text: str) -> list[str]:
    pattern = re.compile(r"<a\s+[^>]*>(.*?)</a>", re.IGNORECASE | re.DOTALL)
    return [re.sub(r"\s+", " ", match).strip() for match in pattern.findall(html_text)]


def review_html_draft(html_text: str) -> list[str]:
    findings: list[str] = []
    lower_html = html_text.lower()

    if "<h1" not in lower_html:
        findings.append("Page needs one clear h1 heading.")
    if "<main" not in lower_html:
        findings.append("Page should use a main content region.")
    for label in find_link_labels(html_text):
        if label.lower() in WEAK_LINK_LABELS:
            findings.append(f"Replace weak link label: {label!r}.")
    image_tags = re.findall(r"<img\s+[^>]*>", html_text, flags=re.IGNORECASE)
    for image in image_tags:
        if " alt=" not in image.lower():
            findings.append("Image tag is missing alt text.")
    if "production ready" in lower_html or "guaranteed" in lower_html:
        findings.append("Remove inflated readiness claim.")

    return findings


draft = """
<main>
  <h1>Alex Rivera Python Portfolio</h1>
  <p>Projects are ready for mentor feedback.</p>
  <a href="#projects">Review project evidence</a>
  <img src="learning-log.png" alt="Screenshot of fictional learning log report">
</main>
"""

print(review_html_draft(draft) or ["HTML draft passes beginner readability checks."])
```

Regular expressions are enough for this small teaching example, but larger HTML tools should use proper parsers.

## ⚠️ Common Mistakes

- Using "click here" as link text.
- Adding screenshots without explaining what they show.
- Making headings decorative instead of informative.
- Claiming accessibility is only a design concern.
- Treating simple checks as complete accessibility certification.

## 💡 Reminder

Accessibility starts with respecting the reader: structure, labels, descriptions, and honest status language.

## 🧼 Clean-Code Lens

- Keep weak-label lists easy to update.
- Return readable findings.
- Avoid live network checks for local drafts.
- Use small functions for extraction and review.
- Explain the limits of simple text checks.

## 🧪 Practice Tasks

1. Add a check for more than one `<h1>`.
2. Add a check that requires an `id="projects"` section.
3. Add two stronger link labels for portfolio projects.
4. Write alt text for a fictional screenshot.
5. Explain why these checks are not a full accessibility audit.

## ✅ Knowledge Check

1. What does accessibility mean in this lesson?
2. Why is "click here" a weak link label?
3. Why should meaningful images have alt text?
4. What professional habit does a readable portfolio demonstrate?
5. Why should learners avoid calling simple checks a certification?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: more people, use page, structure, descriptions
END

QUESTION 2
BEGIN
  CONSIDER: vague, no destination, weak scan value
END

QUESTION 3
BEGIN
  CONSIDER: non-visual reader, context, meaningful image
END

QUESTION 4
BEGIN
  CONSIDER: user care, clarity, reviewability, professionalism
END

QUESTION 5
BEGIN
  CONSIDER: limited checker, no contrast, no keyboard test, no assistive tech
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: re](https://docs.python.org/3.14/library/re.html)
- [Official Python 3.14 documentation: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)
- [W3C Web Accessibility Initiative: Accessibility fundamentals](https://www.w3.org/WAI/fundamentals/)

## 🧭 Takeaways

- Clear structure helps portfolio reviewers inspect your work.
- Descriptive links and image text are beginner-friendly accessibility habits.
- Local checks are useful, but they do not replace a real accessibility review.

