from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ScopeItem:
    name: str
    owner: str
    in_scope: bool
    reason: str


def review_scope(items: list[ScopeItem]) -> list[str]:
    notes: list[str] = []
    for item in items:
        status = "IN SCOPE" if item.in_scope else "OUT OF SCOPE"
        if not item.name.strip() or not item.owner.strip():
            raise ValueError("scope items need a name and owner")
        notes.append(f"{status}: {item.name} | owner={item.owner} | reason={item.reason}")
    return notes


if __name__ == "__main__":
    sample = [
        ScopeItem("login form", "web team", True, "accepts untrusted credentials"),
        ScopeItem("production password reset system", "identity team", False, "not authorized for this training review"),
    ]
    print("\n".join(review_scope(sample)))
