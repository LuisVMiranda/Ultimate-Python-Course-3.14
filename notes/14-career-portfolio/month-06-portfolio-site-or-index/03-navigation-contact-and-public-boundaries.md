# 03 - Navigation, Contact, and Public Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a simple navigation plan for a portfolio index.
- Write contact text without exposing private information.
- Distinguish public portfolio content from private notes.
- Validate links before adding them to a homepage.
- Explain why local-only drafts should not pretend to be published.

## 🧠 Layman Explanation

Navigation is a set of signs. Contact text is a doorbell. Public boundaries are the fence around private material.

A portfolio homepage needs all three. Readers need to move around, know how to reach you professionally, and avoid seeing personal details that should stay private.

> Mental model: a public portfolio should show professional evidence, not your private workspace.

## 🌍 Why This Matters

Portfolio pages often accidentally reveal too much: personal phone numbers, private paths, real client names, account screenshots, or drafts that were never meant to be public. A careful learner proves judgment by keeping the public surface small and intentional.

| Content Type | Public-Friendly Version | Keep Private |
|---|---|---|
| Contact | Professional profile link or contact form note | Home address or personal account recovery details |
| Project link | Repository README or local demo note | Private drive path |
| Screenshot | Redacted fictional data | Real customer or classmate data |
| Draft note | "Ready for feedback" | Internal frustration notes |

## 📚 Concept Walkthrough

| Term | Meaning | Portfolio Use |
|---|---|---|
| Navigation item | A visible link or section jump | Helps readers scan |
| Contact boundary | Rule for how readers may contact you | Reduces oversharing |
| Public surface | Material visible to others | Needs careful review |
| Private marker | Text that suggests content should not be public | Blocks publication |

This course uses fictional examples. When you build a real portfolio later, review every link and screenshot before sharing it.

## 💻 Code Example

This example checks simple navigation and contact entries without opening network connections.

```python
from dataclasses import dataclass


PRIVATE_MARKERS = ("private", "do not publish", "home address", "real customer", "C:/Users/")
ALLOWED_LINK_PREFIXES = ("#", "https://", "mailto:")


@dataclass(frozen=True)
class NavigationItem:
    label: str
    href: str


@dataclass(frozen=True)
class ContactBlock:
    heading: str
    text: str
    href: str


def contains_private_marker(text: str) -> bool:
    lowered = text.lower()
    return any(marker.lower() in lowered for marker in PRIVATE_MARKERS)


def review_link(label: str, href: str) -> list[str]:
    findings: list[str] = []
    if len(label.strip()) < 3:
        findings.append("Link label is too short.")
    if not href.startswith(ALLOWED_LINK_PREFIXES):
        findings.append(f"{label}: link must be a page anchor, HTTPS URL, or mail link.")
    if contains_private_marker(f"{label} {href}"):
        findings.append(f"{label}: private marker found.")
    return findings


def review_public_surface(nav_items: tuple[NavigationItem, ...], contact: ContactBlock) -> list[str]:
    findings: list[str] = []
    if len(nav_items) < 3:
        findings.append("Include at least three navigation items.")
    for item in nav_items:
        findings.extend(review_link(item.label, item.href))
    findings.extend(review_link(contact.heading, contact.href))
    if contains_private_marker(contact.text):
        findings.append("Contact text contains private material.")
    if "fictional" not in contact.text.lower() and "professional" not in contact.text.lower():
        findings.append("Contact text should describe a professional boundary.")
    return findings


navigation = (
    NavigationItem("Projects", "#projects"),
    NavigationItem("Evidence", "#evidence"),
    NavigationItem("Contact", "mailto:portfolio@example.com"),
)
contact = ContactBlock(
    heading="Professional Contact",
    text="Use this fictional portfolio contact for professional feedback requests.",
    href="mailto:portfolio@example.com",
)

print(review_public_surface(navigation, contact) or ["Public surface is ready for review."])
```

This checker does not send email, open links, or publish anything. It only reviews text and link shape.

## ⚠️ Common Mistakes

- Placing real private paths on a public page.
- Using personal contact details without thinking about exposure.
- Adding too many navigation links for a small portfolio.
- Linking to drafts that are not ready for review.
- Treating a local HTML file as published proof.

## 💡 Reminder

Public portfolio content should be intentional, fictional in practice examples, and free of private markers.

## 🧼 Clean-Code Lens

- Keep private-marker checks centralized.
- Validate link prefixes before rendering.
- Review contact text separately from navigation.
- Avoid network calls in beginner validation scripts.
- Use clear names like `public_surface` and `contact_boundary`.

## 🧪 Practice Tasks

1. Add `https://github.com/example/example` as a fictional project link.
2. Add a rule that rejects labels longer than forty characters.
3. Add a rule that requires an `#projects` navigation item.
4. Write a professional contact note that does not include private data.
5. Explain why local portfolio drafts should say "draft" or "ready for feedback."

## ✅ Knowledge Check

1. What is a public surface?
2. Why should contact text have boundaries?
3. Why does the checker avoid opening network links?
4. What kinds of links are allowed in the example?
5. What should block a portfolio page from publication?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: visible material, homepage, links, screenshots, public reader
END

QUESTION 2
BEGIN
  CONSIDER: privacy, professional channel, avoid oversharing
END

QUESTION 3
BEGIN
  CONSIDER: local-only, deterministic, safe validation, no live target
END

QUESTION 4
BEGIN
  CONSIDER: page anchor, HTTPS, mail link
END

QUESTION 5
BEGIN
  CONSIDER: private marker, unsafe contact, broken link shape, misleading claim
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [GitHub Docs: Managing your profile README](https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-github-profile/customizing-your-profile/managing-your-profile-readme)

## 🧭 Takeaways

- Navigation should help readers inspect evidence quickly.
- Contact text should invite professional feedback without exposing private details.
- A portfolio homepage needs a privacy review before it becomes public.

