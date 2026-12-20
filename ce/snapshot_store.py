"""Durable compressed inventory snapshot used for carry-forward and shrink guards."""
from __future__ import annotations

import gzip
import json
import os
from pathlib import Path
from typing import Any


def load_snapshot(path: Path) -> list[dict[str, Any]]:
    try:
        with gzip.open(path, "rt", encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, list) and all(isinstance(x, dict) for x in data):
            return data
    except (OSError, ValueError, EOFError):
        pass
    return []


def save_snapshot(path: Path, items: list[dict[str, Any]]) -> None:
    """Atomically write a deterministic gzip snapshot (mtime=0) to avoid noisy diffs."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "wb") as raw:
        with gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz:
            gz.write(json.dumps(items, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    os.replace(tmp, path)


def is_suspicious_shrink(previous_count: int, new_count: int, *, min_previous: int = 20, ratio: float = 0.85) -> bool:
    """True when a refresh loses a material share of the durable inventory unexpectedly."""
    if previous_count < min_previous:
        return False
    return new_count < max(1, int(previous_count * ratio))
