from __future__ import annotations

import hashlib
import mimetypes
import os
import platform
from datetime import datetime, timezone
from typing import Dict, Any


def _to_iso(ts: float | None) -> str | None:
    if ts is None:
        return None
    return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()


def _human_size(num: int) -> str:
    units = ["B", "KB", "MB", "GB", "TB"]
    size = float(num)
    for u in units:
        if size < 1024.0 or u == units[-1]:
            return f"{size:.2f} {u}"
        size /= 1024.0
    return f"{num} B"


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _birthtime(stat) -> float | None:
    # Coba birthtime (macOS), jika tidak ada pakai ctime (Windows)
    if hasattr(stat, "st_birthtime"):
        return getattr(stat, "st_birthtime", None)
    # Windows: getctime adalah creation time
    if platform.system().lower().startswith("win"):
        return stat.st_ctime
    # Linux: tidak ada birthtime portable, kembalikan None
    return None


def read_file_info(path: str) -> Dict[str, Any]:
    if not os.path.isfile(path):
        raise FileNotFoundError(f"File tidak ditemukan: {path}")

    stat = os.stat(path)
    size = stat.st_size
    mime, _ = mimetypes.guess_type(path)

    info: Dict[str, Any] = {
        "name": os.path.basename(path),
        "path": os.path.abspath(path),
        "size_bytes": size,
        "size_human": _human_size(size),
        "mime": mime or "application/octet-stream",
        "sha256": _sha256(path),
        "modified_iso": _to_iso(stat.st_mtime),
        "created_iso": _to_iso(_birthtime(stat)),
    }
    return info
