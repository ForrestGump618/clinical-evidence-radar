"""Add-only MedNote V2 content protocol fields shared by both radar publishers.

Legacy fields (id/title/abstract/assessment/...) stay untouched. Optional V2 fields are added
only when they have a real value from upstream data; nothing is fabricated for missing fields.
"""
from __future__ import annotations

from typing import Any
from .hotscore import _identifiers, _normalize_doi


def canonical_identity(item: dict[str, Any], site: str) -> str:
    ids = _identifiers(item)
    for key in ("doi", "pmid", "nct", "arxiv", "repo"):
        if key in ids:
            return f"{key}:{ids[key]}"
    return f"content:{site}:{item.get('id')}"


def enrich_items(items: list[dict[str, Any]], site: str, hot: dict[str, Any], source_meta: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    source_meta = source_meta or {}
    event_by_id: dict[str, dict[str, Any]] = {}
    for event in hot.get("clusters") or []:
        for member in event.get("event_members") or []:
            cid = str(member.get("content_id") or "")
            raw_id = cid.split(":", 1)[1] if cid.startswith(site + ":") else cid
            event_by_id[raw_id] = event
    out: list[dict[str, Any]] = []
    for original in items:
        item = dict(original)
        raw_id = str(item.get("id") or "")
        item["schema_version"] = 2
        item["content_id"] = f"{site}:{raw_id}"
        item["canonical_id"] = canonical_identity(item, site)
        item["content_type"] = item.get("item_type") or item.get("content_type") or "unknown"
        sid = str(item.get("source") or "")
        meta = source_meta.get(sid) or {}
        item["source_type"] = str(item.get("source_kind") or meta.get("kind") or item.get("source_type") or ("clinical" if site == "clinical" else "ai4s"))
        item["updated_at"] = item.get("updated_at") or item.get("published_at") or item.get("first_seen_at")
        if site == "clinical":
            topics = [t for t in (item.get("specialty_name"), item.get("specialty_id"), item.get("research_label"), item.get("news_label"), item.get("guideline", {}).get("guideline_type") if isinstance(item.get("guideline"), dict) else None) if t]
            entities = {
                "diseases": [x for x in (item.get("conditions") or []) if x],
                "interventions": [x for x in (item.get("interventions") or []) if x],
            }
        else:
            topics = [t for t in (item.get("tags") or []) if t]
            entities = {
                "diseases": [x for x in (item.get("diseases") or []) if x],
                "methods": [x for x in (item.get("ai_methods") or []) if x],
                "diseases_terms": [x for x in (item.get("diseases") or []) if x],
            }
            if item.get("track_name") or (item.get("meta") or {}).get("track"):
                topics.insert(0, item.get("track_name") or (item.get("meta") or {}).get("track"))
        if topics:
            item["topics"] = list(dict.fromkeys(topics))[:12]
        entities = {k: list(dict.fromkeys(v))[:16] for k, v in entities.items() if v}
        if entities:
            item["entities"] = entities
        dims = (item.get("assessment") or {}).get("evidence_dimensions") if site == "clinical" else item.get("quality_dimensions")
        if isinstance(dims, dict) and dims:
            item["quality_dimensions" if site != "clinical" else "evidence_dimensions"] = dims
        event = event_by_id.get(raw_id)
        if event:
            item["event_id"] = event.get("event_id") or event.get("id")
            item["canonical_event_id"] = event.get("canonical_id")
            if event.get("version_count", 0) > 1:
                item["version_history"] = event.get("version_history") or []
                item["version_count"] = event.get("version_count", 1)
        urls: list[str] = []
        for key in ("url",):
            if item.get(key):
                urls.append(str(item[key]))
        for src in item.get("sources") or []:
            if isinstance(src, dict) and src.get("url"):
                urls.append(str(src["url"]))
        if urls:
            item["source_urls"] = list(dict.fromkeys(urls))[:8]
        out.append(item)
    return out
