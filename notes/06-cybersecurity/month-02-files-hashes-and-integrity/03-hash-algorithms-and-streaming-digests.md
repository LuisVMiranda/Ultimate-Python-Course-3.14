# 03 - Hash Algorithms and Streaming Digests

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Choose a suitable hash algorithm for file integrity examples.
- Explain why MD5 and SHA1 are not used for security decisions.
- Hash files in chunks instead of loading entire files into memory.
- Use `hashlib.file_digest()` safely with binary files.
- Test that different file contents produce different digests.

## 🧠 Layman Explanation

A hash algorithm is the recipe for making the fingerprint. Some old fingerprint recipes are too easy to fool, so modern security work uses stronger ones.

For file integrity in this course, SHA-256 is the default. It is widely available in Python, produces a 64-character hexadecimal digest, and is a good teaching baseline.

> Mental model: choose a hash recipe that is strong enough before you trust the fingerprint.

## 🌍 Why This Matters

Security tools often compare digests across releases, backups, logs, or evidence bundles. If a tool uses a weak algorithm for a security decision, an attacker may be able to create two different files with the same digest. That is called a collision.

Streaming also matters. Reading a whole large file into memory is wasteful. Reading chunks keeps the tool more stable and makes the code usable on ordinary laptops.

## 📚 Concept Walkthrough

| Algorithm | Course Use | Security Note |
|---|---|---|
| SHA-256 | Default for file integrity examples | Good beginner baseline |
| SHA-512 | Also strong, larger digest | Useful in some policies |
| BLAKE2 | Modern option in Python | Good to know, not needed yet |
| SHA1 | Legacy compatibility only | Avoid for security decisions |
| MD5 | Legacy checksum only | Avoid for security decisions |

Python's `hashlib` gives a common interface: create a hash object, feed bytes with `update()`, and ask for `hexdigest()`.

## 💻 Code Example

```python
from __future__ import annotations

import hashlib
import shutil
import unittest
from pathlib import Path


APPROVED_ALGORITHMS = {"sha256", "sha512", "blake2b"}


def digest_file(path: Path, algorithm: str = "sha256") -> str:
    if algorithm not in APPROVED_ALGORITHMS:
        raise ValueError(f"algorithm is not approved for this lesson: {algorithm}")
    digest = hashlib.new(algorithm)
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def digest_file_with_helper(path: Path) -> str:
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


class StreamingDigestTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(".verification-temp/cyber-month02-lesson03")
        if self.base.exists():
            shutil.rmtree(self.base)
        self.base.mkdir(parents=True)
        self.file_a = self.base / "a.txt"
        self.file_b = self.base / "b.txt"
        self.file_a.write_text("release=1\n", encoding="utf-8")
        self.file_b.write_text("release=2\n", encoding="utf-8")

    def test_same_file_matches_helper_digest(self) -> None:
        self.assertEqual(digest_file(self.file_a), digest_file_with_helper(self.file_a))

    def test_different_files_have_different_digests(self) -> None:
        self.assertNotEqual(digest_file(self.file_a), digest_file(self.file_b))

    def test_rejects_weak_algorithm_for_security_context(self) -> None:
        with self.assertRaises(ValueError):
            digest_file(self.file_a, "md5")


if __name__ == "__main__":
    unittest.main()
```

The helper function `hashlib.file_digest()` is convenient for file-like objects opened in binary mode. The manual chunked version is also useful because it makes the memory behavior easy to see.

## ⚠️ Common Mistakes

| Mistake | Why It Matters | Better Habit |
|---|---|---|
| Using MD5 because it is short | Known collision weakness | Use SHA-256 for security examples |
| Reading the whole file at once | Memory spikes on large files | Read chunks |
| Hashing text strings directly | Encoding confusion | Open files in binary mode |
| Comparing only file names | Names can stay the same while bytes change | Compare digests |
| Treating a digest as encryption | Hashes do not hide all facts about data | Use hashes only for integrity here |

## 💡 Reminder

A digest is not encryption. It helps compare bytes; it does not make a file secret.

## 🧼 Clean-Code Lens

- Name approved algorithms explicitly.
- Keep binary file access inside the digest function.
- Use a chunk size that is easy to explain.
- Raise a clear error for weak or unsupported algorithms.
- Test changed content, same content, and rejected algorithms.

## 🧪 Practice Tasks

1. Add `sha3_256` to the approved algorithm set.
2. Add a test that SHA-256 digests are 64 hex characters.
3. Change the chunk size to a named constant.
4. Add a function that returns both algorithm name and digest.
5. Write a paragraph explaining why this lesson does not teach password hashing yet.

## ✅ Knowledge Check

1. Why is SHA-256 a good default for this lesson?
2. Why should MD5 and SHA1 be avoided for security decisions?
3. Why does chunked reading improve stability?
4. Why should file hashing use binary mode?
5. What does a hash not provide?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: sha3_256, hex length, CHUNK_SIZE, algorithm field, password-hash boundary
  WATCH: do not present raw SHA-256 as password storage
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: strong baseline, collision weaknesses, memory bounds, exact bytes, not encryption
END
```

## 🔗 Resources

- [Python 3.14 `hashlib`](https://docs.python.org/3.14/library/hashlib.html)
- [Python 3.14 `hmac`](https://docs.python.org/3.14/library/hmac.html)
- [Python 3.14 Binary I/O](https://docs.python.org/3.14/library/io.html)
- [OWASP Cryptographic Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html)

## 🧭 Takeaways

- SHA-256 is the course default for file integrity examples.
- MD5 and SHA1 should not drive security decisions.
- Streaming digests keep memory use bounded.
- Binary mode avoids text-encoding surprises.
- Hashing detects changes; it does not encrypt data.

