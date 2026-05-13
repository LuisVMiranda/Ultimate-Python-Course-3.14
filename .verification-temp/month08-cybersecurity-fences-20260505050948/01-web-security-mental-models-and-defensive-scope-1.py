from __future__ import annotations

from dataclasses import dataclass


RISK_KEYWORDS = {
    "template": "output encoding review",
    "html": "output encoding review",
    "sql": "parameterized query review",
    "cookie": "session cookie review",
    "csrf": "state-changing request review",
    "admin": "authorization review",
    "owner": "object ownership review",
}


@dataclass(frozen=True)
class RouteNote:
    route: str
    method: str
    description: str
    owner: str


def classify_route(note: RouteNote) -> list[str]:
    if not note.route.startswith("/"):
        raise ValueError("route must start with /")
    if note.method.upper() not in {"GET", "POST", "PUT", "PATCH", "DELETE"}:
        raise ValueError("unsupported HTTP method for this review")
    if not note.owner.strip():
        raise ValueError("route notes need an owner")

    text = f"{note.route} {note.description}".lower()
    matches = sorted({label for keyword, label in RISK_KEYWORDS.items() if keyword in text})
    if note.method.upper() in {"POST", "PUT", "PATCH", "DELETE"}:
        matches.append("state-changing request review")
    return matches or ["general input validation review"]


if __name__ == "__main__":
    route = RouteNote(
        route="/admin/posts/delete",
        method="POST",
        description="Deletes a blog post owned by another user account",
        owner="web team",
    )
    for item in classify_route(route):
        print(f"- {item}")

