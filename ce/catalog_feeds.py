"""Large, staggered catalog of public clinical-research RSS/Atom feeds."""
from __future__ import annotations

import functools
import json
import re
from pathlib import Path
from typing import Any

from .news_sources import _fetch_one

CATALOG_PATH = Path(__file__).with_name("catalog_feeds.json")
BLOCKED_DOMAINS = ("mdpi.com", "frontiersin.org")


def is_blocked_item(item: dict[str, Any]) -> bool:
    """Hard publisher blocklist applied to fresh feeds, carry-forward and history."""
    source = str(item.get("source") or "").strip().lower()
    if source.startswith(("mdpi_", "frontiers_")):
        return True
    doi = str(item.get("doi") or "").strip().lower().removeprefix("https://doi.org/").removeprefix("http://doi.org/")
    if doi.startswith(("10.3390/", "10.3389/")):
        return True
    meta = item.get("meta") or {}
    parts = [item.get("source_name"), item.get("venue"), item.get("organization"), item.get("url"),
             meta.get("feed_url"), meta.get("homepage"), meta.get("platform")]
    for src in item.get("sources") or []:
        if isinstance(src, dict):
            parts.extend([src.get("source"), src.get("source_name"), src.get("url")])
    blob = " ".join(str(x or "") for x in parts).lower()
    if any(dom in blob for dom in BLOCKED_DOMAINS):
        return True
    source_name = str(item.get("source_name") or "").strip().lower()
    return source_name.startswith("frontiers") or source_name.endswith("· mdpi") or str(meta.get("platform") or "").lower() in ("mdpi", "frontiers")

CLINICAL_RESEARCH_RE = re.compile(
    r"(?:\bclinical\b|\btrial\b|\bphase\s*(?:1|2|3|i{1,3}|iv)\b|randomi[sz]ed|\befficacy\b|\bsafety\b|"
    r"\bguideline\b|\bconsensus\b|\bsystematic review\b|\bmeta-analysis\b|\bcohort\b|\bmortality\b|"
    r"\bsurvival\b|\boutcomes?\b|\bdiagnos[ie]s\b|\btherapy\b|\btreatment\b|\bpatients?\b|\bdrug\b|\bvaccin\w*|"
    r"\bantibod\w*|\bcancer\b|\btumou?r\b|\boncol\w*|\bdiabet\w*|\bobesity\b|\bcardio\w*|\bstroke\b|"
    r"\balzheimer\w*|\binfect\w*|\bimmun\w*|\bsurgery\b|\bnursing\b|\brehabilitation\b|\bdepression\b|"
    r"\bschizophrenia\b|\bsepsis\b|\bhepatitis\b|\bkidney\b|\brenal\b|\brespiratory\b|\bcovid\b|"
    r"临床试验|随机对照|临床研究|疗效|安全性|患者|适应证|适应症|指南|共识|Meta分析|队列研究)",
    re.I,
)
# 忽略仅在背景中提到肿瘤、药物、免疫等泛词的基础研究。
CLINICAL_STUDY_RE = re.compile(
    r"\b(?:patients?|participants?|clinical (?:trial|practice|outcome|decision|study|studies)|"
    r"real[- ]world|human cohort|clinical guideline|consensus statement|diagnostic accuracy|"
    r"systematic review|meta-analysis|prospective cohort|retrospective study|phase (?:[123]|i{1,3}) trial)\b|"
    r"临床试验|临床研究|患者|队列研究|指南|共识", re.I,
)

RESEARCH_NOISE_RE = re.compile(
    r"^\s*(?:opinion:|editors?.{0,2} picks|editorial board|masthead|table of contents|issue information|cover image|correction|erratum|retraction notice|"
    r"front cover|back cover|contents|index|author index|subject index|thanks to (?:our )?reviewers|announcement)\b",
    re.I,
)


def _load_catalog() -> list[dict[str, Any]]:
    try:
        doc = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    except Exception:
        return []
    return [x for x in (doc.get("feeds") or []) if isinstance(x, dict) and x.get("id") and x.get("url")
            and str(x.get("platform") or "").lower() not in ("mdpi", "frontiers")
            and not str(x.get("id") or "").lower().startswith(("mdpi_", "frontiers_"))
            and not any(dom in str(x.get("url") or "").lower() for dom in BLOCKED_DOMAINS)]


def collect_catalog_feed(session: Any, now: Any, feed: dict[str, Any]) -> list[dict[str, Any]]:
    cfg = {
        "id": feed["id"], "name": feed["name"], "org": feed.get("platform") or feed["name"],
        "url": feed["url"], "homepage": feed.get("homepage") or feed["url"],
        "label": "期刊研究", "group": "research", "group_id": feed["id"],
        "include": CLINICAL_RESEARCH_RE.pattern, "exclude": RESEARCH_NOISE_RE.pattern,
        "item_type": "drug_news", "max_items": 12, "max_age": 120,
        "venue": feed["name"],
    }
    rows, err = _fetch_one(cfg, now)
    if err and "nature.com/" in feed["url"]:
        # 正式刊名里的句点会影响 MED 题名匹配，例如 Nature reviews. Clinical oncology。
        from .evidence_sources import europe_pmc
        title = feed["name"].split(" · ")[0]
        indexed = title.replace("Nature Reviews ", "Nature Reviews. ")
        try:
            matched = europe_pmc(session, now, sid=feed["id"], label=title,
                              query=f'JOURNAL:"{indexed}"', journal=True)
            if not matched:
                raise ValueError("本次未检出符合条件的临床研究")
            return matched
        except Exception as fallback:
            raise RuntimeError(f"{err} / {str(fallback)[:95]}") from fallback
    if err:
        raise RuntimeError(err)
    kind = str(feed.get("kind") or "journal_feed")
    out: list[dict[str, Any]] = []
    for row in rows:
        if not CLINICAL_STUDY_RE.search(f"{row.get('title')} {row.get('abstract')}"):
            continue
        row = dict(row)
        row["item_type"] = "research"
        row["source_kind"] = kind
        row["source"] = feed["id"]
        row["source_name"] = feed["name"]
        row["research_group"] = "preprint" if ("preprint" in kind or str(feed["id"]).startswith("arxiv_")) else "journal"
        row["research_label"] = "预印本研究" if row["research_group"] == "preprint" else "期刊研究"
        row["venue"] = feed["name"]
        row["organization"] = feed.get("platform") or feed["name"]
        row["abstract"] = row.get("abstract") or row.get("summary_en") or row.get("title") or ""
        row["news_group"] = "research"
        row["news_label"] = row["research_label"]
        row["meta"] = {"feed_id": feed["id"], "feed_url": feed["url"], "homepage": feed.get("homepage", ""),
                       "platform": feed.get("platform", ""), "channel_label": row["research_label"]}
        out.append(row)
    return out[:2]


CATALOG_FEEDS = _load_catalog()
CATALOG_SOURCE_DEFS: list[dict[str, Any]] = []
for _feed in CATALOG_FEEDS:
    CATALOG_SOURCE_DEFS.append({
        "id": _feed["id"], "name": _feed["name"], "kind": _feed.get("kind") or "journal_feed",
        "homepage": _feed.get("homepage") or _feed.get("url") or "", "platform": _feed.get("platform") or "",
        "method": "公开 RSS/Atom；按临床研究、试验、指南与治疗相关性筛选，最多保留最近 2 条，交错刷新" + ("。RSS 异常时按刊名从 Europe PMC 补采" if "nature.com/" in _feed["url"] else ""),
        "fetcher": functools.partial(collect_catalog_feed, feed=_feed), "interval_minutes": 120, "catalog": True,
    })
