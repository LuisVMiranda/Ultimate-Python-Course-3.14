from __future__ import annotations

import html
from urllib.parse import quote, urlsplit


ALLOWED_PROFILE_SCHEMES = {"https"}


def safe_display_name(raw_name: str) -> str:
    name = " ".join(raw_name.split())
    if not 1 <= len(name) <= 80:
        raise ValueError("display name must be 1-80 visible characters")
    return html.escape(name, quote=True)


def safe_profile_link(raw_url: str) -> str:
    parsed = urlsplit(raw_url.strip())
    if parsed.scheme not in ALLOWED_PROFILE_SCHEMES or not parsed.netloc:
        raise ValueError("profile links must use https and include a host")
    safe_path = quote(parsed.path or "/", safe="/")
    return parsed._replace(path=safe_path, query="", fragment="").geturl()


def render_profile_card(display_name: str, profile_url: str) -> str:
    safe_name = safe_display_name(display_name)
    safe_link = html.escape(safe_profile_link(profile_url), quote=True)
    return f'<article><h2>{safe_name}</h2><a href="{safe_link}">Profile</a></article>'


if __name__ == "__main__":
    print(render_profile_card("Ava <script>", "https://example.com/users/Ava Smith"))

