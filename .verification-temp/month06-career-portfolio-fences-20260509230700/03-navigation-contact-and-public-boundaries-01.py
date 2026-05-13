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