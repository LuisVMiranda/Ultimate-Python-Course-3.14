# HTTP Cache Headers and Private Data

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain HTTP caching in everyday language.
- Choose basic `Cache-Control` values for public and private responses.
- Generate simple ETags for unchanged public data.
- Return `304 Not Modified` for conditional requests.
- Avoid caching responses that contain private or user-specific data.

## 🧠 Layman Explanation

HTTP cache headers are like labels on a package. They tell browsers, proxies, and other systems whether the package can be reused, who may reuse it, and when it should be checked again.

> Key mental model: server-side caching saves your app work; HTTP caching helps clients and intermediaries avoid asking for the same response again.

If the response is a public product list, reuse may be helpful. If the response is a user's private dashboard, reuse by the wrong place can become a privacy incident.

## 🌍 Why This Matters

Professional web systems often use browser caches, reverse proxies, CDNs, and API clients. Even when your Python app does not implement those tools directly, your response headers influence how they behave.

The beginner mistake is to think "cache everything because cache means fast." The professional habit is to classify the response first: public, private, frequently changing, security-sensitive, or unsafe to store.

## 📚 Concept Walkthrough

| Header | Meaning | Example Use |
|---|---|---|
| `Cache-Control: public` | Shared caches may store the response. | Public catalog or documentation page. |
| `Cache-Control: private` | A browser may store it, but shared caches should not. | User-specific dashboard response. |
| `Cache-Control: no-store` | Do not store the response. | Login, payment, token, or sensitive account response. |
| `max-age=60` | Reuse for up to 60 seconds. | Public data that can be briefly stale. |
| `ETag` | A version fingerprint for a response body. | Client can ask if content changed. |
| `If-None-Match` | Client sends an ETag it already has. | Server may answer `304 Not Modified`. |

HTTP caching should be explicit. Silence can let clients and intermediaries make choices you did not intend.

## 💻 Code Example

This example builds a public JSON response with an ETag and handles a simple conditional request.

```python
from dataclasses import dataclass
from hashlib import sha256
from http import HTTPStatus
import json


@dataclass(frozen=True)
class Request:
    headers: dict[str, str]


@dataclass(frozen=True)
class Response:
    status: HTTPStatus
    body: str
    headers: dict[str, str]


def make_etag(body: str) -> str:
    digest = sha256(body.encode("utf-8")).hexdigest()
    return f'"{digest[:16]}"'


def public_catalog_response(request: Request, products: list[dict[str, object]]) -> Response:
    body = json.dumps({"data": products}, sort_keys=True, separators=(",", ":"))
    etag = make_etag(body)

    if request.headers.get("If-None-Match") == etag:
        return Response(
            status=HTTPStatus.NOT_MODIFIED,
            body="",
            headers={
                "Cache-Control": "public, max-age=60",
                "ETag": etag,
            },
        )

    return Response(
        status=HTTPStatus.OK,
        body=body,
        headers={
            "Content-Type": "application/json",
            "Cache-Control": "public, max-age=60",
            "ETag": etag,
        },
    )


def private_dashboard_response(username: str) -> Response:
    body = json.dumps({"data": {"username": username, "unread_messages": 3}})
    return Response(
        status=HTTPStatus.OK,
        body=body,
        headers={
            "Content-Type": "application/json",
            "Cache-Control": "no-store",
        },
    )


if __name__ == "__main__":
    request = Request(headers={})
    response = public_catalog_response(request, [{"sku": "A-100", "name": "Notebook"}])
    print(response.status.value, response.headers)
```

The ETag here is based on the response body. If the public body changes, the ETag changes too.

## ⚠️ Common Mistakes

- Sending `public` cache headers on authenticated user-specific responses.
- Forgetting `no-store` on login, token, payment, or account pages.
- Building ETags from private fields that should not influence a public response.
- Returning a body with `304 Not Modified`.
- Assuming HTTP cache headers replace server-side permission checks.

## 💡 Reminder

Before choosing a cache header, ask who is allowed to reuse this response.

## 🧼 Clean-Code Lens

- Create helper functions for common cache policies.
- Keep private and public response builders separate.
- Use stable JSON ordering when hashing response bodies for ETags.
- Do not include secrets or private raw data in cache keys, ETags, or logs.
- Test both first requests and conditional repeat requests.

## 🧪 Practice Tasks

1. Add a `cache_public_json()` helper that sets `Content-Type`, `Cache-Control`, and `ETag`.
2. Add a `no_store_json()` helper for sensitive responses.
3. Test that a matching `If-None-Match` returns `304 Not Modified`.
4. Explain why a user's dashboard should not use `public, max-age=60`.
5. List three endpoint types that should use `no-store`.

## ✅ Knowledge Check

1. What does `Cache-Control: public` allow?
2. What does `no-store` communicate?
3. What is an ETag used for?
4. Why should private data not be cached publicly?
5. Why does a `304 Not Modified` response usually have no body?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: public helper, private helper, matching etag, sensitive endpoints
  WATCH: authenticated responses, token pages, private dashboards
END

KNOWLEDGE CHECK
BEGIN
  USE: shared cache, do not store, version fingerprint, privacy boundary, client already has body
END
```

## 🔗 Resources

- [Official Python `hashlib` documentation](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python `http.HTTPStatus` documentation](https://docs.python.org/3.14/library/http.html#http.HTTPStatus)
- [Official Python `json` documentation](https://docs.python.org/3.14/library/json.html)
- [MDN HTTP caching guide](https://developer.mozilla.org/en-US/docs/Web/HTTP/Caching)

## 🧭 Takeaways

- HTTP cache headers tell clients and shared systems how reuse should work.
- Public and private responses need different cache policies.
- ETags let clients avoid downloading unchanged public content.
- Cache headers are performance tools and privacy boundaries.
