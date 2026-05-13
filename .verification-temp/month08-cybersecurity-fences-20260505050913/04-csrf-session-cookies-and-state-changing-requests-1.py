from __future__ import annotations

import hmac
import secrets
from http.cookies import SimpleCookie


def new_csrf_token() -> str:
    return secrets.token_urlsafe(32)


def verify_csrf_token(expected: str, submitted: str) -> bool:
    if not expected or not submitted:
        return False
    return hmac.compare_digest(expected, submitted)


def build_session_cookie(session_id: str) -> str:
    if len(session_id) < 24:
        raise ValueError("session identifiers must be unpredictable and long")
    cookie = SimpleCookie()
    cookie["session_id"] = session_id
    cookie["session_id"]["httponly"] = True
    cookie["session_id"]["secure"] = True
    cookie["session_id"]["samesite"] = "Lax"
    cookie["session_id"]["path"] = "/"
    return cookie.output(header="").strip()


if __name__ == "__main__":
    stored_token = new_csrf_token()
    submitted_token = stored_token
    print("csrf ok:", verify_csrf_token(stored_token, submitted_token))
    print(build_session_cookie(secrets.token_urlsafe(32)))

