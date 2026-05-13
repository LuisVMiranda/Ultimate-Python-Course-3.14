from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from time import sleep
from urllib.parse import urlparse


class FakeTransport:
    def __init__(self, payloads: dict[str, str]) -> None:
        self._payloads = payloads

    def fetch_text(self, url: str) -> str:
        sleep(0.02)
        if url not in self._payloads:
            raise LookupError(f"No fake payload for {url}")
        return self._payloads[url]


def validate_https_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError(f"Only fictional HTTPS URLs are accepted: {url}")
    if parsed.username or parsed.password:
        raise ValueError("Credentials must not appear in URLs.")
    return url


def fetch_preview(url: str, transport: FakeTransport) -> str:
    clean_url = validate_https_url(url)
    text = transport.fetch_text(clean_url)
    return text[:40]


def fetch_many(urls: list[str], transport: FakeTransport) -> dict[str, str]:
    results: dict[str, str] = {}
    with ThreadPoolExecutor(max_workers=3, thread_name_prefix="preview") as pool:
        future_to_url = {
            pool.submit(fetch_preview, url, transport): url
            for url in urls
        }

        for future in as_completed(future_to_url):
            url = future_to_url[future]
            try:
                results[url] = f"ok: {future.result()}"
            except (LookupError, ValueError) as error:
                results[url] = f"error: {error}"

    return results


def main() -> None:
    payloads = {
        "https://docs.local/intro.txt": "Welcome to the internal guide.",
        "https://docs.local/setup.txt": "Install from the approved package source.",
    }
    urls = [
        "https://docs.local/intro.txt",
        "https://docs.local/missing.txt",
        "file:///private/report.txt",
        "https://docs.local/setup.txt",
    ]

    for url, status in fetch_many(urls, FakeTransport(payloads)).items():
        print(f"{url} -> {status}")


if __name__ == "__main__":
    main()
