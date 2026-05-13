from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    user_id: int
    role: str
    active: bool = True


@dataclass(frozen=True)
class Note:
    note_id: int
    owner_id: int
    title: str
    archived: bool = False


def can_view_note(user: User, note: Note) -> bool:
    if not user.active:
        return False
    if user.role == "admin":
        return True
    return user.user_id == note.owner_id and not note.archived


def authorize_note_view(user: User, note: Note) -> str:
    if can_view_note(user, note):
        return "allow"
    return "deny: user is not allowed to view this note"


if __name__ == "__main__":
    owner = User(user_id=10, role="member")
    stranger = User(user_id=20, role="member")
    note = Note(note_id=7, owner_id=10, title="deployment checklist")
    print(authorize_note_view(owner, note))
    print(authorize_note_view(stranger, note))

