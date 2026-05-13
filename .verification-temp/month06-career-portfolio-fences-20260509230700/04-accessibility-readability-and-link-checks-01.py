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