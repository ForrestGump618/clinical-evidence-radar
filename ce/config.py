from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SITE_NAME = "Clinical Evidence Radar"
SITE_TITLE = "临床证据雷达"
SITE_SUBTITLE = "临床指南与关键临床试验追踪"
SITE_URL = os.getenv("CE_SITE_URL", "https://forrestgump618.github.io/clinical-evidence-radar/").rstrip("/") + "/"
SITE_DESCRIPTION = "追踪关键临床试验结果与权威机构最新临床指南，按医学学科分类，用 AI 辅助判断结果明确性、证据价值与是否新增循证医学证据。"
VERSION = "1.0.0"
BEIJING = timezone(__import__("datetime").timedelta(hours=8))


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def local_dt(dt: datetime) -> datetime:
    return dt.astimezone(BEIJING)


def parse_iso(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return dt.astimezone(timezone.utc) if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def read_json(path: Path, default: Any) -> Any:
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    return default


def write_json(path: Path, value: Any, *, indent: int = 0) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=indent) + "\n", encoding="utf-8")

