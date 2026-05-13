from __future__ import annotations

import argparse
import re
import unittest
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from threading import Lock
from time import sleep
from urllib.parse import urlparse


SAFE_NAME_PATTERN = re.compile(r"[^a-zA-Z0-9._-]+")


@dataclass(frozen=True)
class DownloadJob:
    url: str
    output_name: str


@dataclass(frozen=True)
class DownloadResult:
    url: str
    output_name: str
    status: str
    detail: str


class FakeTransport:
    def __init__(self, payloads: dict[str, str]) -> None:
        self._payloads = payloads

    def fetch_text(self, url: str) -> str:
        sleep(0.01)
        if url not in self._payloads:
            raise LookupError("No fake payload exists for this URL.")
        return self._payloads[url]


class Manifest:
    def __init__(self) -> None:
        self._lock = Lock()
        self._rows: list[DownloadResult] = []

    def add(self, result: DownloadResult) -> None:
        with self._lock:
            self._rows.append(result)

    def rows(self) -> list[DownloadResult]:
        with self._lock:
            return list(self._rows)


def validate_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError("Only fictional HTTPS URLs are accepted.")
    if parsed.username or parsed.password:
        raise ValueError("Credentials must not be embedded in URLs.")
    return url


def safe_output_path(output_dir: Path, output_name: str) -> Path:
    safe_name = SAFE_NAME_PATTERN.sub("_", output_name).strip("._")
    if not safe_name:
        raise ValueError("Output name must contain at least one safe character.")

    base = output_dir.resolve()
    target = (base / safe_name).resolve()
    if base != target and base not in target.parents:
        raise ValueError("Output path escaped the approved directory.")
    return target


def download_one(job: DownloadJob, output_dir: Path, transport: FakeTransport) -> DownloadResult:
    try:
        clean_url = validate_url(job.url)
        target = safe_output_path(output_dir, job.output_name)
        text = transport.fetch_text(clean_url)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        return DownloadResult(job.url, target.name, "ok", f"{len(text)} characters written")
    except (LookupError, OSError, ValueError) as error:
        return DownloadResult(job.url, job.output_name, "error", str(error))


def download_many(
    jobs: list[DownloadJob],
    output_dir: Path,
    transport: FakeTransport,
    max_workers: int = 3,
) -> list[DownloadResult]:
    if max_workers < 1:
        raise ValueError("max_workers must be at least 1.")

    manifest = Manifest()
    with ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="downloader") as pool:
        futures = [
            pool.submit(download_one, job, output_dir, transport)
            for job in jobs
        ]
        for future in as_completed(futures):
            manifest.add(future.result())

    return sorted(manifest.rows(), key=lambda result: result.output_name)


def demo(output_dir: Path) -> list[DownloadResult]:
    payloads = {
        "https://docs.local/intro": "Welcome to the fictional documentation set.\n",
        "https://docs.local/setup": "Install approved tools before running examples.\n",
    }
    jobs = [
        DownloadJob("https://docs.local/intro", "intro.txt"),
        DownloadJob("https://docs.local/setup", "setup.txt"),
        DownloadJob("https://docs.local/missing", "missing.txt"),
        DownloadJob("file:///private/secret.txt", "secret.txt"),
    ]
    return download_many(jobs, output_dir, FakeTransport(payloads))


class DownloaderTests(unittest.TestCase):
    def test_successful_download_writes_inside_output_dir(self) -> None:
        output_dir = Path("generated/month05-threaded-downloader-test")
        payloads = {"https://docs.local/intro": "hello"}
        jobs = [DownloadJob("https://docs.local/intro", "intro.txt")]

        results = download_many(jobs, output_dir, FakeTransport(payloads), max_workers=1)

        self.assertEqual(results[0].status, "ok")
        self.assertEqual((output_dir / "intro.txt").read_text(encoding="utf-8"), "hello")

    def test_missing_payload_is_reported_per_item(self) -> None:
        jobs = [DownloadJob("https://docs.local/missing", "missing.txt")]

        results = download_many(jobs, Path("generated/month05-threaded-downloader-test"), FakeTransport({}), max_workers=1)

        self.assertEqual(results[0].status, "error")
        self.assertIn("No fake payload", results[0].detail)

    def test_unsafe_url_is_rejected(self) -> None:
        jobs = [DownloadJob("https://user:pass@docs.local/private", "private.txt")]

        results = download_many(jobs, Path("generated/month05-threaded-downloader-test"), FakeTransport({}), max_workers=1)

        self.assertEqual(results[0].status, "error")
        self.assertIn("Credentials", results[0].detail)

    def test_output_name_is_sanitized(self) -> None:
        target = safe_output_path(Path("generated/month05-threaded-downloader-test"), "../team guide?.txt")

        self.assertEqual(target.name, "team_guide_.txt")

    def test_worker_count_must_be_positive(self) -> None:
        with self.assertRaises(ValueError):
            download_many([], Path("generated/month05-threaded-downloader-test"), FakeTransport({}), max_workers=0)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the safe threaded downloader capstone.")
    parser.add_argument("--output-dir", default="generated/month05-threaded-downloader-demo")
    parser.add_argument("--test", action="store_true", help="Run deterministic tests instead of the demo.")
    args = parser.parse_args()

    if args.test:
        unittest.main(argv=["threaded-downloader-tests"], exit=False)
        return

    for result in demo(Path(args.output_dir)):
        print(f"{result.status.upper()}: {result.output_name} from {result.url} -> {result.detail}")


if __name__ == "__main__":
    main()
