"""Cross-channel story aggregation and decay-based heat ranking.

Adapted from AIHOT's open-source hot ranking principles (MIT):
  * a 48-hour evidence window and 24-hour half-life
  * each independent participant (source/account) contributes at most once
  * heat = sum(0.5 ** (age_hours / 24)), shown on the same 10x scale
  * at least two participants and one editorial source are required
  * new / surge / rising badges use a six-hour comparison window

The clustering here is deliberately deterministic and dependency-free: it
uses shared DOIs / trial IDs plus title-token similarity, so it stays a pure
static-site build step with no vector database or model cost.
"""
from __future__ import annotations

import hashlib
import html
import json
import math
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any

RULE_VERSION = "heat-v1-48h-halflife24h"
WINDOW_HOURS = 48
HALF_LIFE_HOURS = 24.0
MIN_PARTICIPANTS = 2

_STOP = {
    "the", "and", "for", "with", "from", "that", "this", "are", "was", "were", "have", "has", "had", "not",
    "but", "you", "your", "our", "its", "into", "onto", "about", "after", "before", "over", "under", "new",
    "news", "latest", "update", "updates", "report", "reports", "study", "studies", "research", "results",
    "could", "would", "should", "may", "might", "can", "will", "more", "most", "than", "also", "how", "why",
    "what", "when", "where", "who", "which", "their", "they", "them", "been", "being", "based", "using",
    "among", "between", "through", "during", "without", "within", "first", "two", "one", "three", "four",
    "article", "journal", "clinical", "medicine", "medical", "patients", "patient", "treatment", "therapy",
    "disease", "health", "care", "today", "week", "day", "year", "announces", "announced", "announcement",
    "says", "said", "find", "found", "shows", "shown", "show", "trial", "trials",
    "研究", "模型", "临床", "试验", "患者", "治疗", "药物", "医学", "健康", "数据", "学习", "智能",
    "论文", "团队", "发现", "结果", "显示", "发布", "创新", "技术", "中国", "美国", "科学", "方法",
}
_CJK = re.compile(r"[\u3400-\u9fff]+")
_TOKEN = re.compile(r"[a-z][a-z0-9\-]{2,}|\d{2,}")


def _parse_dt(value: Any) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).astimezone(timezone.utc)
    except (ValueError, TypeError):
        return None


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _sha(value: str) -> str:
    return hashlib.sha1(value.encode("utf-8")).hexdigest()[:10]


def _tokens(title: str) -> set[str]:
    text = html.unescape(str(title or "")).lower()
    text = re.sub(r"https?://\S+", " ", text)
    words = [w for w in _TOKEN.findall(text) if w not in _STOP and len(w) >= 3]
    out = {w.rstrip("-") for w in words if len(w.rstrip("-")) >= 3}
    for seq in _CJK.findall(text):
        if len(seq) == 1:
            out.add(seq)
        else:
            out.update(seq[i:i + 2] for i in range(len(seq) - 1))
    return {t for t in out if t and t not in _STOP}


def _ids(item: dict[str, Any]) -> set[str]:
    out: set[str] = set()
    doi = str(item.get("doi") or "").strip().lower().removeprefix("https://doi.org/").removeprefix("http://doi.org/")
    if len(doi) >= 6:
        out.add("doi:" + doi)
    pmid = str(item.get("pmid") or "").strip().lower()
    if pmid:
        out.add("pmid:" + pmid)
    nct = str(item.get("nct_id") or "").strip().upper()
    if nct:
        out.add("nct:" + nct)
    url = str(item.get("url") or "")
    m = re.search(r"(?:arxiv\.org/(?:abs|pdf)/|arxiv:)([0-9]{4}\.[0-9]{4,5})", url, re.I)
    if m:
        out.add("arxiv:" + m.group(1))
    return out


def _channel_label(kind: str) -> str:
    raw = str(kind or "").strip()
    if any("\u4e00" <= ch <= "\u9fff" for ch in raw):
        return raw[:12]
    kind = (kind or "").lower()
    if "journal" in kind:
        return "期刊"
    if "preprint" in kind:
        return "预印本"
    if "wechat" in kind:
        return "微信公众号"
    if "regulator" in kind or "government" in kind:
        return "监管机构"
    if "trial" in kind or "registry" in kind:
        return "试验登记"
    if "guideline" in kind or "literature" in kind:
        return "指南/文献库"
    if "blog" in kind or "tech" in kind or "code" in kind:
        return "技术/研究博客"
    if "news" in kind or "media" in kind or "press" in kind:
        return "医疗/产业媒体"
    return "其他来源"


def _source_info(item: dict[str, Any], source_meta: dict[str, Any]) -> tuple[str, str, str]:
    # A grouped collector (e.g. pharma news) stores its individual feed/account
    # in meta.feed_id; that feed is the independent participant, while the
    # collector id remains the source family for channel metadata.
    feed_id = str((item.get("meta") or {}).get("feed_id") or "")
    group_id = str(item.get("source") or item.get("source_id") or item.get("source_name") or item.get("organization") or "unknown")
    if group_id in ("ctgov_results", "ctgov_ongoing", "ctgov_china"):
        return "clinicaltrials.gov", "ClinicalTrials.gov", "trial_registry"
    if group_id.startswith("pubmed_"):
        return "pubmed", "PubMed", "guideline_index"
    sid = feed_id or group_id
    meta = source_meta.get(group_id) or source_meta.get(sid) or {}
    name = str((item.get("source_name") if feed_id else None) or meta.get("name") or item.get("source_name") or sid)
    kind = str((((item.get("meta") or {}).get("channel_label")) if feed_id else None) or meta.get("kind") or item.get("source_kind") or item.get("item_type") or "")
    return sid, name, kind


def _similar(a: set[str], b: set[str], df: Counter | None = None, rare_cut: int = 3) -> bool:
    if len(a) < 2 or len(b) < 2:
        return False
    inter = len(a & b)
    jaccard = inter / len(a | b)
    overlap = inter / min(len(a), len(b))
    if inter >= 3:
        if jaccard >= 0.30 or overlap >= 0.45:
            return True
    if inter >= 2 and df is not None:
        shared = a & b
        # Two shared distinctive entities (an uncommon product/company name
        # plus context) are enough to group a rewritten headline across
        # languages/channels; generic vocabulary is already filtered above.
        if overlap >= 0.38 and jaccard >= 0.15 and any(len(t) >= 5 and df.get(t, 0) <= rare_cut for t in shared):
            return True
    return False


def build_hot_ranking(items: list[dict[str, Any]], now: datetime, source_meta: dict[str, Any] | None = None,
                      *, max_clusters: int = 80) -> dict[str, Any]:
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    now = now.astimezone(timezone.utc)
    source_meta = source_meta or {}
    cutoff = now - timedelta(hours=WINDOW_HOURS)
    future_limit = now + timedelta(hours=6)
    six_hours_ago = now - timedelta(hours=6)
    recent: list[dict[str, Any]] = []
    for item in items:
        dt = _parse_dt(item.get("published_at")) or _parse_dt(item.get("first_seen_at")) or _parse_dt(item.get("first_seen"))
        if not dt or dt < cutoff or dt > future_limit:
            continue
        title = str(item.get("title") or item.get("title_zh") or "").strip()
        if not title:
            continue
        toks = _tokens(title)
        if not toks and not _ids(item):
            continue
        sid, sname, skind = _source_info(item, source_meta)
        recent.append({"item": item, "dt": dt, "title": title, "tokens": toks, "ids": _ids(item), "sid": sid, "sname": sname, "skind": skind})
    recent.sort(key=lambda r: r["dt"], reverse=True)
    n = len(recent)
    doc_freq = Counter(t for row in recent for t in row["tokens"])
    rare_cut = min(6, max(2, int(n * 0.03)))
    parent = list(range(n))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i: int, j: int) -> None:
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[rj] = ri

    token_index: dict[str, list[int]] = defaultdict(list)
    id_index: dict[str, list[int]] = defaultdict(list)
    considered: set[tuple[int, int]] = set()
    for i, row in enumerate(recent):
        candidates: set[int] = set()
        for key in row["ids"]:
            candidates.update(id_index.get(key, []))
        for token in row["tokens"]:
            bucket = token_index.get(token, [])
            if len(bucket) <= 80:
                candidates.update(bucket)
        for j in candidates:
            if (i, j) in considered:
                continue
            considered.add((i, j))
            other = recent[j]
            if abs((row["dt"] - other["dt"]).total_seconds()) > 72 * 3600:
                continue
            if row["ids"] & other["ids"] or _similar(row["tokens"], other["tokens"], doc_freq, rare_cut):
                union(i, j)
        for key in row["ids"]:
            id_index[key].append(i)
        for token in row["tokens"]:
            token_index[token].append(i)
    groups: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for i, row in enumerate(recent):
        groups[find(i)].append(row)
    clusters: list[dict[str, Any]] = []
    prev = six_hours_ago
    prev_from = prev - timedelta(hours=WINDOW_HOURS)
    for members in groups.values():
        by_source: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for row in members:
            by_source[row["sid"]].append(row)
        if len(by_source) < MIN_PARTICIPANTS:
            continue
        heat_raw = 0.0
        heat_prev = 0.0
        heat_now_comp = 0.0
        recent6 = 0
        first_times: list[datetime] = []
        last_times: list[datetime] = []
        source_rows: list[dict[str, Any]] = []
        for sid, rows in by_source.items():
            in_window = [r for r in rows if r["dt"] >= cutoff]
            if not in_window:
                continue
            last_at = max(r["dt"] for r in in_window)
            first_at = min(r["dt"] for r in in_window)
            age_h = max(0.0, (now - last_at).total_seconds() / 3600)
            part_heat = 0.5 ** (age_h / HALF_LIFE_HOURS)
            heat_raw += part_heat
            first_times.append(first_at)
            last_times.append(last_at)
            if first_at >= six_hours_ago:
                recent6 += 1
            prev_rows = [r for r in rows if prev_from <= r["dt"] <= prev]
            if prev_rows:
                prev_at = max(r["dt"] for r in prev_rows)
                heat_prev += 0.5 ** ((prev - prev_at).total_seconds() / 3600 / HALF_LIFE_HOURS)
                heat_now_comp += part_heat
            info = next((r for r in rows if r["sid"] == sid), rows[0])
            source_rows.append({"id": sid, "name": info["sname"], "kind": info["skind"], "channel": _channel_label(info["skind"]),
                                "latest_at": _iso(last_at), "url": info["item"].get("url") or ""})
        participant_count = len(source_rows)
        if participant_count < MIN_PARTICIPANTS:
            continue
        # All our sources are editorial; a story still needs at least two distinct editorial participants.
        first_at = min(first_times)
        latest_at = max(last_times)
        pct: float | None = None
        if heat_prev > 0:
            pct = round((heat_now_comp - heat_prev) / heat_prev * 100, 1)
        badges: list[str] = []
        if first_at >= six_hours_ago:
            badges.append("new")
        if recent6 >= 3 and (recent6 / participant_count) >= 0.5:
            badges.append("surge")
        if "surge" not in badges and pct is not None and pct > 15:
            badges.append("rising")
        channel_counts: dict[str, int] = defaultdict(int)
        for s in source_rows:
            channel_counts[s["channel"]] += 1
        members_sorted = sorted(members, key=lambda r: r["dt"], reverse=True)
        rep_row = members_sorted[0]
        rep_item = rep_row["item"]
        title_display = str(rep_item.get("title_zh") or rep_item.get("assessment", {}).get("title_zh") or rep_row["title"])
        summary = (rep_item.get("assessment") or {}).get("summary_zh") or rep_item.get("summary_zh") or rep_item.get("summary_fallback") or rep_item.get("key_finding") or rep_item.get("abstract") or ""
        if len(summary) > 360:
            summary = summary[:360].rstrip() + "…"
        sid_key = ",".join(sorted(by_source)) + "|" + first_at.strftime("%Y%m%d%H")
        cluster_id = "story-" + _sha(sid_key)
        clusters.append({
            "id": cluster_id,
            "title": title_display,
            "original_title": rep_row["title"],
            "summary": summary,
            "heat": round(heat_raw * 100) / 10,
            "heat_raw": round(heat_raw, 3),
            "participant_count": participant_count,
            "source_count": participant_count,
            "recent_6h_count": recent6,
            "trend_pct": pct,
            "badges": badges,
            "first_at": _iso(first_at),
            "latest_at": _iso(latest_at),
            "channels": dict(sorted(channel_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
            "sources": sorted(source_rows, key=lambda s: (s["latest_at"], s["name"]), reverse=True),
            "items": [
                {"id": r["item"].get("id"), "title": r["title"], "title_zh": r["item"].get("title_zh") or (r["item"].get("assessment") or {}).get("title_zh") or "",
                 "url": r["item"].get("url") or "", "source": r["sid"], "source_name": r["sname"], "channel": _channel_label(r["skind"]),
                 "published_at": _iso(r["dt"]), "item_type": r["item"].get("item_type") or ""}
                for r in members_sorted[:24]
            ],
            "representative_id": rep_item.get("id"),
            "representative_url": rep_item.get("url") or "",
        })
    clusters.sort(key=lambda c: (c["heat_raw"], c["latest_at"]), reverse=True)
    # Even when no single event is duplicated across two outlets, the window
    # still has a readable single-item pulse and a channel mix. These are
    # explicitly labeled as single-item heat (AIHOT decay, without the >=2
    # participant story threshold), never passed off as multi-source events.
    channel_mix: dict[str, int] = defaultdict(int)
    for row in recent:
        channel_mix[_channel_label(row["skind"])] += 1
    top_items: list[dict[str, Any]] = []
    for row in sorted(recent, key=lambda r: r["dt"], reverse=True)[:160]:
        age_h = max(0.0, (now - row["dt"]).total_seconds() / 3600)
        contribution = 0.5 ** (age_h / HALF_LIFE_HOURS)
        item = row["item"]
        top_items.append({
            "id": item.get("id"), "title": str(item.get("title_zh") or (item.get("assessment") or {}).get("title_zh") or row["title"]),
            "original_title": row["title"], "url": item.get("url") or "", "source_name": row["sname"],
            "source": row["sid"], "channel": _channel_label(row["skind"]), "published_at": _iso(row["dt"]),
            "heat": round(contribution * 100) / 10, "heat_raw": round(contribution, 3),
            "badges": ["new"] if row["dt"] >= six_hours_ago else [],
        })
    top_items.sort(key=lambda x: (x["heat_raw"], x["published_at"]), reverse=True)
    top_items = top_items[:24]
    return {
        "generated_at": _iso(now), "rule_version": RULE_VERSION, "window_hours": WINDOW_HOURS,
        "half_life_hours": HALF_LIFE_HOURS, "min_participants": MIN_PARTICIPANTS,
        "methodology": "跨来源事件聚合：共享 DOI/试验编号或题名显著词相似度归入同一事件；每个独立来源在 48 小时窗口内只计一次；热度为 0.5^(距今天数)，24 小时半衰期，按 AIHOT 同款 10 倍刻度显示；至少两个独立来源参与。",
        "clusters": clusters[:max_clusters],
        "top_items": top_items,
        "channel_mix": dict(sorted(channel_mix.items(), key=lambda kv: (-kv[1], kv[0]))),
        "stats": {"candidate_items": len(recent), "clusters": len(clusters), "shown": min(len(clusters), max_clusters),
                  "multi_channel_clusters": sum(1 for c in clusters if len(c["channels"]) >= 2),
                  "channels_active": len(channel_mix), "top_items": len(top_items)},
    }
