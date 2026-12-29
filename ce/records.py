"""规范化文献身份、保留既有深链和跨来源证据线索。"""
from __future__ import annotations

import hashlib
import re
from collections import defaultdict
from datetime import timedelta
from urllib.parse import parse_qs, unquote, urlsplit

from .catalog_feeds import is_blocked_item
from .config import iso, parse_iso
from .hotscore import _normalize_doi


def item_id(item):
    raw = str(item.get("external_id") or item.get("title") or "unknown")
    return "ce" + hashlib.sha1(raw.encode("utf-8")).hexdigest()[:10]


def article_doi(item):
    """只接受显式 DOI 或指向论文本身的出版商 URL，不扫描摘要中的引用。"""
    raw = item.get("doi")
    if not raw and item.get("item_type") in {"research", "guideline"}:
        link = urlsplit(item.get("url") or "")
        path = unquote(link.path)
        if link.hostname in ("nature.com", "www.nature.com") and re.fullmatch(r"/articles/s[\w-]+/?", path):
            raw = "10.1038/" + path.rstrip("/").split("/")[-1]
        elif link.hostname == "journals.plos.org":
            raw = parse_qs(link.query).get("id", [""])[0]
        elif link.hostname in ("doi.org", "dx.doi.org"):
            raw = path.lstrip("/")
        else:
            match = re.search(r"/doi/(?:(?:full|abs|abstract|pdf|epdf)/)?(10\.\d{4,9}/[^/]+?)/?$", path, re.I)
            if match:
                raw = match[1]
    doi = _normalize_doi(raw)
    return doi if re.fullmatch(r"10\.\d{4,9}/[^\s?#]+", doi) else None


def _quality(item):
    tr = item.get("trial_results") or {}
    return (
        bool(item.get("guideline")), bool(tr.get("has_results")), bool(tr.get("primary_outcomes")),
        bool(item.get("pmid")), item.get("updated_at") or item["published_at"],
        item["published_at"], len(item.get("abstract") or ""),
    )


def merge_records(raw, seen, now):
    valid = []
    doi_by_pmid = defaultdict(set)
    for row in raw:
        dt = parse_iso(row.get("published_at"))
        ext = str(row.get("external_id") or "").strip()
        if not ext or not dt or dt < now - timedelta(days=240):
            continue
        item = dict(row, external_id=ext, doi=article_doi(row))
        if item.get("news_group") == "regulator":
            item["source_kind"] = "regulator_news"
        if is_blocked_item(item):
            continue
        if dt > now + timedelta(days=14):
            dt = now.replace(hour=0, minute=0, second=0, microsecond=0)
        item["published_at"] = iso(dt)
        item["id"] = item_id(item)
        if item.get("pmid") and item["doi"]:
            doi_by_pmid[str(item["pmid"])].add(item["doi"])
        valid.append(item)

    groups = defaultdict(list)
    for item in valid:
        pmid = str(item.get("pmid") or "")
        key = ("external", item["external_id"])
        if item.get("item_type") in {"research", "guideline"}:
            if not item["doi"] and pmid and len(doi_by_pmid[pmid]) == 1:
                item["doi"] = next(iter(doi_by_pmid[pmid]))
            if item["doi"]:
                key = ("doi", item["doi"])
            elif pmid:
                key = ("pmid", pmid)
        groups[key].append(item)

    def first(row):
        return (seen.get(row["id"]) or {}).get("first_seen") or row.get("first_seen_at") or iso(now)

    for rows in groups.values():
        # 旧链接按首见优先，字段按数据完整性和更新时间优先，相同条件保留本轮采集值。
        identity = min(rows, key=lambda x: (first(x), x["id"]))
        item = dict(max(rows, key=_quality))
        item.update(id=identity["id"], external_id=identity["external_id"], first_seen_at=first(identity))
        sources = {}
        for row in [item, *rows]:
            for src in [row, *(row.get("sources") or [])]:
                if not isinstance(src, dict) or not src.get("source"):
                    continue
                key = (src.get("source"), src.get("url") or "")
                sources.setdefault(key, {k: src.get(k) for k in ("source", "source_name", "url")})
        item["sources"] = list(sources.values())
        for entry in [item, *item["sources"]]:
            if entry.get("source") == "asco_post_conferences":
                entry["source_name"] = "The ASCO Post · 会议报告"
        # 从摘要提取的登记号只做关联，不用它合并随访、二次分析和试验原始登记。
        text = " ".join(str(item.get(k) or "") for k in ("nct_id", "title", "abstract"))
        item["trial_refs"] = sorted(set(re.findall(r"\bNCT\d{8}\b", text.upper())))
        prior = next((x for x in rows if x.get("first_seen_at")), None)
        changes = []
        if prior:
            for key, label in [("trial_results", "结局"), ("status", "登记状态"), ("title", "题名"),
                               ("abstract", "摘要"), ("enrollment", "入组人数")]:
                if prior.get(key) != item.get(key):
                    changes.append(label)
        item["tracked_at"] = iso(now) if changes else (prior or {}).get("tracked_at") or first(identity)
        item["changed_fields"] = changes or (prior or {}).get("changed_fields") or []
        yield item


def link_trials(items):
    # 摘要中可能出现多个 NCT 编号，显示匹配依据，不推断研究人群相同。
    groups = defaultdict(list)
    for item in items:
        item.pop("related_records", None)
        for nct in item["trial_refs"]:
            groups[nct].append(item)
    for nct, members in groups.items():
        for item in members:
            for other in members:
                if item["id"] == other["id"]:
                    continue
                item.setdefault("related_records", []).append({"id": other["id"], "title": other["title"], "nct": nct})


def select_priorities(items, now, limit=4):
    """首页优先近期有结果的试验、指南和研究，按专科分散。原有评估分不变。"""
    def eligible(row):
        if row["item_type"] == "trial":
            return bool((row.get("trial_results") or {}).get("has_results"))
        return row["item_type"] in {"research", "guideline"}

    def rank(row):
        value = (row.get("assessment") or {}).get("evidence_value_score") or 0
        days = max(0, (now - parse_iso(row["published_at"])).days)
        return value * (0.5 ** (days / 45)), row["published_at"], row["id"]

    candidates = sorted(filter(eligible, items), key=rank, reverse=True)
    picked, specs = [], set()
    for row in candidates:
        if row["specialty_id"] not in specs:
            picked.append(row)
            specs.add(row["specialty_id"])
            if len(picked) >= limit:
                return picked
    return (picked + [row for row in candidates if row not in picked])[:limit]
