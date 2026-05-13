from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
import json
import stat
import unittest


@dataclass(frozen=True)
class MetadataRecord:
    path: str
    kind: str
    size_bytes: int
    permission_text: str
    permission_octal: str
    owner: str
    group: str
    modified_timestamp: float
    is_symlink: bool


def safe_owner(path: Path) -> str:
    try:
        return path.owner()
    except (KeyError, NotImplementedError, OSError):
        return "unknown"
    except Exception:
        return "unsupported"


def safe_group(path: Path) -> str:
    try:
        return path.group()
    except (KeyError, NotImplementedError, OSError):
        return "unknown"
    except Exception:
        return "unsupported"


def classify_kind(mode: int) -> str:
    if stat.S_ISDIR(mode):
        return "directory"
    if stat.S_ISREG(mode):
        return "file"
    if stat.S_ISLNK(mode):
        return "symlink"
    return "other"


def collect_metadata(path: Path) -> MetadataRecord:
    info = path.lstat()
    permissions = stat.S_IMODE(info.st_mode)
    return MetadataRecord(
        path=str(path),
        kind=classify_kind(info.st_mode),
        size_bytes=info.st_size,
        permission_text=stat.filemode(info.st_mode),
        permission_octal=oct(permissions),
        owner=safe_owner(path),
        group=safe_group(path),
        modified_timestamp=info.st_mtime,
        is_symlink=path.is_symlink(),
    )


class MetadataTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path("server-audit-metadata-lab")
        self.root.mkdir(exist_ok=True)
        self.file_path = self.root / "app.log"
        self.file_path.write_text("startup ok\n", encoding="utf-8")

    def test_collects_file_metadata(self) -> None:
        record = collect_metadata(self.file_path)
        self.assertEqual(record.kind, "file")
        self.assertGreater(record.size_bytes, 0)
        self.assertTrue(record.permission_octal.startswith("0o"))

    def test_collects_directory_metadata(self) -> None:
        record = collect_metadata(self.root)
        self.assertEqual(record.kind, "directory")

    def test_record_is_json_ready(self) -> None:
        record = collect_metadata(self.file_path)
        payload = json.dumps(asdict(record), sort_keys=True)
        self.assertIn("permission_text", payload)


if __name__ == "__main__":
    unittest.main()