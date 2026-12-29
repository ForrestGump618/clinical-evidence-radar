#!/usr/bin/env python3
"""Fail CI when the first-screen / lazy-shard payload budget regresses."""
from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path


def gz(path: Path) -> int:
    return len(gzip.compress(path.read_bytes(), compresslevel=6))


def main() -> int:
    dist = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    data = dist / "data"
    meta = json.loads((data / "meta.json").read_text(encoding="utf-8"))
    storage = meta.get("storage") or {}
    problems: list[str] = []
    print("[budget] clinical evidence payload report (gzip)")
    for name, budget in [("start.json", 60), ("version.json", 1), ("quick.json", 1800)]:
        size = gz(data / name)
        print(f"  {name}: {size/1024:.1f} KB")
        if size > budget * 1024:
            problems.append(f"{name} {size/1024:.1f}KB > {budget}KB")
    home = data / "home.json"
    if home.exists():
        size = gz(home)
        print(f"  home.json: {size / 1024:.1f} KB")
        if size > 300 * 1024:
            problems.append(f"home.json {size / 1024:.1f}KB > 300KB")
    pages = sorted((data / "index").rglob("1.json"))
    if not pages:
        problems.append("no index pages generated")
    else:
        worst = max(pages, key=gz)
        size = gz(worst)
        print(f"  worst first index page ({worst.relative_to(data)}): {size / 1024:.1f} KB")
        if size > 300 * 1024:
            problems.append(f"first index page {size / 1024:.1f}KB > 300KB")
    details = list((data / "details").glob("*.json"))
    if details:
        worst = max(details, key=gz)
        size = gz(worst)
        print(f"  worst detail shard: {size / 1024:.1f} KB")
        if size > 250 * 1024:
            problems.append(f"detail shard {size / 1024:.1f}KB > 250KB")
    search = data / "search.json"
    if search.exists():
        size = gz(search)
        print(f"  lazy search.json (including original abstracts): {size / 1024:.1f} KB")
        if size > 3 * 1024 * 1024:
            problems.append(f"search.json {size / 1024:.1f}KB > 3MB")
    assets = [p for p in (dist / "assets").glob("*") if p.suffix in (".js", ".css")]
    if assets:
        size = sum(gz(p) for p in assets)
        print(f"  JS + CSS: {size / 1024:.1f} KB")
        if size > 300 * 1024:
            problems.append(f"JS+CSS {size / 1024:.1f}KB > 300KB")
    print(f"  storage format: {storage.get('format', '?')}, views: {len(storage.get('views') or [])}")
    if problems:
        print("[budget] FAILED: " + "; ".join(problems))
        return 1
    print("[budget] OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
