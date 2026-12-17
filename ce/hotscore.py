"""Research-event identity + dual signal ranking (MedNote protocol v2).

Heat is propagation only: 48h window, 24h half-life, each independent source/account once.
Scientific/clinical/technical importance is computed separately from upstream quality signals;
the two are never conflated. Clustering is conservative and identifier-first so unrelated
stories that merely share a buzzword or a year are never merged.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any

RULE_VERSION = "heat-v2-identity-48h-halflife24h"
PROTOCOL_VERSION = "mednote-v2"
WINDOW_HOURS = 48
HALF_LIFE_HOURS = 24.0
MIN_PARTICIPANTS = 2

_STOP_TEXT = (
    "the and for with from that this are was were have has had not but you your our its into onto about after before "
    "over under new news latest update updates report reports study studies research results could would should may "
    "might can will more most than also how why what when where who which their they them been being based using "
    "among between through during without within first two one three four article journal clinical medicine medical "
    "patients patient treatment therapy disease health care today week day year says said show shows found find using "
    "used use efficacy safety analysis trial trials phase outcome outcomes biotech biotechnology industry retrospective "
    "review editorial letter commentary company companies acquisition deal deals billion million announces announcement "
    "announced launch launches launched week month data study researchers scientists new novel"
)
_STOP = set(_STOP_TEXT.split()) | set("研究 临床 试验 患者 治疗 药物 医学 健康 数据 学习 智能 论文 团队 发现 结果 显示 发布 创新 技术 中国 美国 科学 方法 公司 收购 宣布 报告 新闻 最新".split())
_TOKEN = re.compile(r"[a-z][a-z0-9\-]{2,}|\d{2,}")
_CJK = re.compile(r"[\u3400-\u9fff]+")


def _parse_dt(value: Any) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).astimezone(timezone.utc)
    except (ValueError, TypeError):
        return None


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _sha(value: str, n: int = 12) -> str:
    return hashlib.sha1(value.encode("utf-8")).hexdigest()[:n]


def _tokens(title: str) -> set[str]:
    text = html.unescape(str(title or "")).lower()
    text = re.sub(r"https?://\S+", " ", text)
    words = [w.rstrip("-") for w in _TOKEN.findall(text) if w not in _STOP and len(w.rstrip("-")) >= 3]
    out = set(words) | {w for w in words if len(w) >= 5 and not w.isdigit()}
    for seq in _CJK.findall(text):
        if len(seq) == 1:
            if seq not in _STOP:
                out.add(seq)
        else:
            out.update(seq[i:i + 2] for i in range(len(seq) - 1))
    return {t for t in out if t and t not in _STOP and not re.fullmatch(r"(?:19|20)\d{2}", t)}


def _norm_title(title: str) -> str:
    text = html.unescape(str(title or "")).lower()
    return re.sub(r"[^\w\u3400-\u9fff]+", "", text)


def _normalize_doi(value: Any) -> str:
    s = str(value or "").strip().lower()
    s = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", s)
    s = re.sub(r"^doi:\s*", "", s)
    return s.strip().rstrip(".")


def _identifiers(item: dict[str, Any]) -> dict[str, str]:
    out: dict[str, str] = {}
    doi = _normalize_doi(item.get("doi"))
    if len(doi) >= 5 and doi.startswith("10."):
        out["doi"] = doi
    pmid = re.sub(r"\D", "", str(item.get("pmid") or ""))
    if pmid:
        out["pmid"] = pmid
    nct = str(item.get("nct_id") or "").strip().upper()
    if re.fullmatch(r"NCT\d{8}", nct):
        out["nct"] = nct
    arxiv = str(item.get("arxiv_id") or "").strip().lower()
    m = re.search(r"(?:arxiv[:./\s]|abs/|pdf/)(\d{4}\.\d{4,5})", arxiv + " " + str(item.get("url") or "").lower())
    if m:
        out["arxiv"] = m.group(1)
    repo_url = str(item.get("url") or "") + " " + str((item.get("meta") or {}).get("homepage") or "")
    m = re.search(r"github\.com/([a-z0-9_.-]+/[a-z0-9_.-]+)", repo_url, re.I)
    if m:
        out["repo"] = m.group(1).rstrip("/").removesuffix(".git").lower()
    return out


def _canonical(ids: dict[str, str], title: str, raw_id: str) -> tuple[str, str]:
    for key in ("doi", "pmid", "nct", "arxiv", "repo"):
        if key in ids:
            return f"{key}:{ids[key]}", key
    nt = _norm_title(title)
    if len(nt) >= 12:
        return "title:" + _sha(nt, 16), "exact_title"
    return "content:" + raw_id, "content_id"


def _channel_label(kind: str) -> str:
    raw = str(kind or "").strip()
    if any("\u4e00" <= ch <= "\u9fff" for ch in raw):
        return raw[:12]
    kind = raw.lower()
    if "journal" in kind: return "期刊"
    if "preprint" in kind: return "预印本"
    if "wechat" in kind: return "微信公众号"
    if "regulator" in kind or "government" in kind: return "监管机构"
    if "trial" in kind or "registry" in kind: return "试验登记"
    if "guideline" in kind or "literature" in kind: return "指南/文献库"
    if "blog" in kind or "tech" in kind or "code" in kind: return "技术/研究博客"
    if "news" in kind or "media" in kind or "press" in kind: return "医疗/产业媒体"
    return "其他来源"


def _source_info(item: dict[str, Any], source_meta: dict[str, Any]) -> tuple[str, str, str]:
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


def _quality(item: dict[str, Any], site: str) -> float:
    """Importance prior from existing upstream quality fields; no social signals and no fabrication."""
    try:
        if site == "clinical" or item.get("assessment") is not None:
            a = item.get("assessment") or {}
            q = float(a.get("evidence_value_score") or 0)
            if q <= 0:
                return 0.35
            q += {"practice_changing": 14, "high": 8, "moderate": 2, "low": -8, "insufficient": -15}.get(a.get("evidence_value_level"), 0)
            if a.get("status") == "ai": q += 2
            if item.get("item_type") == "trial" and (item.get("trial_results") or {}).get("has_results"): q += 4
            if item.get("item_type") == "guideline": q += 3
            return max(0.0, min(1.0, q / 100.0))
        q = float(item.get("editorial_score") or 0)
        if q <= 0: return 0.4
        if item.get("featured"): q += 3
        if item.get("item_type") == "paper": q += 2
        elif item.get("item_type") in ("preprint", "news"): q -= 3
        return max(0.0, min(1.0, q / 100.0))
    except (TypeError, ValueError):
        return 0.35


def _match(row_a: dict[str, Any], row_b: dict[str, Any]) -> str | None:
    if row_a["ids"] & row_b["ids"]:
        return "identifier"
    a, b = row_a["tokens"], row_b["tokens"]
    if len(a) < 3 or len(b) < 3:
        return None
    # Exact normalized titles are safe even when punctuation/translation spaces differ.
    if row_a["norm_title"] and len(row_a["norm_title"]) >= 14 and row_a["norm_title"] == row_b["norm_title"]:
        return "exact_title"
    inter = len(a & b)
    if inter >= 3:
        jac = inter / len(a | b)
        overlap = inter / min(len(a), len(b))
        if (inter >= 4 and (jac >= 0.56 or (overlap >= 0.78 and inter >= 5))) or (inter >= 3 and (jac >= 0.30 or overlap >= 0.52)):
            return "title_similarity"
    return None


def build_hot_ranking(items: list[dict[str, Any]], now: datetime, source_meta: dict[str, Any] | None = None,
                      *, max_clusters: int = 80, site: str = "") -> dict[str, Any]:
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    now = now.astimezone(timezone.utc)
    source_meta = source_meta or {}
    cutoff = now - timedelta(hours=WINDOW_HOURS)
    future_limit = now + timedelta(hours=6)
    recent: list[dict[str, Any]] = []
    for item in items:
        dt = _parse_dt(item.get("published_at")) or _parse_dt(item.get("first_seen_at")) or _parse_dt(item.get("first_seen"))
        if not dt or dt < cutoff or dt > future_limit:
            continue
        title = str(item.get("title") or item.get("title_zh") or "").strip()
        if not title:
            continue
        sid, sname, skind = _source_info(item, source_meta)
        ids = _identifiers(item)
        # Semantic concept hints are for retrieval/profile features only; they must never
        # dilute identity matching (e.g. two unrelated "foundation model" papers).
        toks = _tokens(title)
        recent.append({
            "item": item, "dt": dt, "title": title, "original_title": str(item.get("title") or title), "norm_title": _norm_title(item.get("title") or title),
            "tokens": toks, "ids": set(f"{k}:{v}" for k, v in ids.items()),
            "id_map": ids, "sid": sid, "sname": sname, "skind": skind,
        })
    recent.sort(key=lambda r: r["dt"], reverse=True)
    n = len(recent)
    if n == 0:
        return _empty(now)
    parent = list(range(n))
    basis: list[set[str]] = [set() for _ in range(n)]

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i: int, j: int, why: str) -> None:
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[rj] = ri
        basis[ri].add(why)
        basis[rj].add(why)

    token_index: dict[str, list[int]] = defaultdict(list)
    id_index: dict[str, list[int]] = defaultdict(list)
    title_index: dict[str, list[int]] = defaultdict(list)
    considered: set[tuple[int, int]] = set()
    for i, row in enumerate(recent):
        candidates: set[int] = set()
        for key in row["ids"]:
            candidates.update(id_index.get(key, []))
        if len(row["norm_title"]) >= 14:
            candidates.update(title_index.get(row["norm_title"], []))
        for token in row["tokens"]:
            bucket = token_index.get(token, [])
            if len(bucket) <= 60:
                candidates.update(bucket)
        for j in candidates:
            key = (min(i, j), max(i, j))
            if key in considered:
                continue
            considered.add(key)
            other = recent[j]
            if abs((row["dt"] - other["dt"]).total_seconds()) > 72 * 3600:
                continue
            why = _match(row, other)
            if why:
                union(i, j, why)
        for key in row["ids"]:
            id_index[key].append(i)
        if len(row["norm_title"]) >= 14:
            title_index[row["norm_title"]].append(i)
        for token in row["tokens"]:
            token_index[token].append(i)
    groups: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for i, row in enumerate(recent):
        groups[find(i)].append(row)
    six_hours_ago = now - timedelta(hours=6)
    prev = six_hours_ago
    prev_from = prev - timedelta(hours=WINDOW_HOURS)
    clusters: list[dict[str, Any]] = []
    for root, members in groups.items():
        by_source: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for row in members:
            by_source[row["sid"]].append(row)
        if len(by_source) < MIN_PARTICIPANTS:
            continue
        heat_raw = heat_prev = heat_now_comp = 0.0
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
        first_at, latest_at = min(first_times), max(last_times)
        pct = round((heat_now_comp - heat_prev) / heat_prev * 100, 1) if heat_prev > 0 else None
        badges = []
        if first_at >= six_hours_ago: badges.append("new")
        if recent6 >= 3 and (recent6 / participant_count) >= 0.5: badges.append("surge")
        if "surge" not in badges and pct is not None and pct > 15: badges.append("rising")
        channel_counts: dict[str, int] = defaultdict(int)
        for s in source_rows:
            channel_counts[s["channel"]] += 1
        members_newest = sorted(members, key=lambda r: r["dt"], reverse=True)
        members_oldest = list(reversed(members_newest))
        rep_row = members_newest[0]
        rep_item = rep_row["item"]
        # Stable event identity anchored to the earliest observed version.
        anchor = members_oldest[0]
        anchor_canonical, anchor_basis = _canonical(anchor["id_map"], anchor["original_title"], str(anchor["item"].get("id") or ""))
        event_seed = f"{site}|{anchor_canonical}"
        event_id = "evt-" + _sha(event_seed, 12)
        all_bases = set().union(*[basis[find(i)] for i, row in enumerate(recent) if row in members]) if members else set()
        identity_basis = "identifier" if "identifier" in all_bases else ("exact_title" if "exact_title" in all_bases else ("content_id" if not all_bases else "title_similarity"))
        versions: list[dict[str, Any]] = []
        seen_versions: set[str] = set()
        for row in members_oldest:
            its = row["item"]
            canonical_key, _ = _canonical(row["id_map"], row["original_title"], str(its.get("id") or ""))
            vkey = canonical_key + "|" + _sha(_norm_title(row["original_title"]), 8)
            if vkey in seen_versions:
                continue
            seen_versions.add(vkey)
            versions.append({
                "version_id": vkey, "canonical_id": canonical_key, "title": row["original_title"], "title_zh": its.get("title_zh") or (its.get("assessment") or {}).get("title_zh") or "",
                "url": its.get("url") or "", "doi": its.get("doi") or "", "pmid": its.get("pmid") or "", "arxiv_id": its.get("arxiv_id") or its.get("id_map", {}).get("arxiv", ""),
                "nct_id": its.get("nct_id") or "", "item_type": its.get("item_type") or "", "source": row["sid"], "source_name": row["sname"],
                "published_at": _iso(row["dt"]), "is_preprint": str(its.get("item_type") or "").lower() in ("preprint",),
            })
        quality = max(_quality(r["item"], site) for r in members)
        sci = round(quality * 100)
        propagation = round(min(100.0, (heat_raw / 4.0) * 100.0), 1)
        rank_score = round(0.55 * sci + 0.45 * propagation, 2)
        importance_dims = {"scientific_or_evidence_importance": sci, "propagation_heat_index": propagation, "rank_score": rank_score}
        if site == "clinical":
            importance_dims["clinical_importance"] = sci
        else:
            importance_dims["technical_breakthrough"] = sci
        title_display = str(rep_item.get("title_zh") or (rep_item.get("assessment") or {}).get("title_zh") or rep_row["title"])
        summary = (rep_item.get("assessment") or {}).get("summary_zh") or rep_item.get("summary_zh") or rep_item.get("summary_fallback") or rep_item.get("key_finding") or rep_item.get("abstract") or ""
        if len(summary) > 360:
            summary = summary[:360].rstrip() + "…"
        clusters.append({
            "id": event_id, "event_id": event_id, "canonical_id": anchor_canonical, "identity_basis": identity_basis,
            "schema_version": 2, "title": title_display, "original_title": rep_row["original_title"], "summary": summary,
            "heat": round(heat_raw * 100) / 10, "heat_raw": round(heat_raw, 3),
            "importance": sci, "importance_dimensions": importance_dims, "rank_score": rank_score,
            "participant_count": participant_count, "source_count": participant_count, "recent_6h_count": recent6,
            "trend_pct": pct, "badges": badges, "first_at": _iso(first_at), "latest_at": _iso(latest_at),
            "channels": dict(sorted(channel_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
            "sources": sorted(source_rows, key=lambda s: (s["latest_at"], s["name"]), reverse=True),
            "items": [
                {"id": r["item"].get("id"), "title": r["original_title"], "title_zh": r["item"].get("title_zh") or (r["item"].get("assessment") or {}).get("title_zh") or "",
                 "url": r["item"].get("url") or "", "source": r["sid"], "source_name": r["sname"], "channel": _channel_label(r["skind"]),
                 "published_at": _iso(r["dt"]), "item_type": r["item"].get("item_type") or ""}
                for r in members_newest[:24]
            ],
            "event_members": [
                {"content_id": f"{site}:{r['item'].get('id')}" if site else str(r["item"].get("id")), "canonical_id": _canonical(r["id_map"], r["original_title"], str(r["item"].get("id") or ""))[0],
                 "source": r["sid"], "source_name": r["sname"], "published_at": _iso(r["dt"]), "url": r["item"].get("url") or ""}
                for r in members_newest[:24]
            ],
            "version_history": versions, "version_count": len(versions), "update_count": max(0, len(versions) - 1),
            "representative_id": rep_item.get("id"), "representative_url": rep_item.get("url") or "",
        })
    clusters.sort(key=lambda c: (c["rank_score"], c["heat_raw"], c["latest_at"]), reverse=True)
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
            "original_title": row["original_title"], "url": item.get("url") or "", "source_name": row["sname"],
            "source": row["sid"], "channel": _channel_label(row["skind"]), "published_at": _iso(row["dt"]),
            "heat": round(contribution * 100) / 10, "heat_raw": round(contribution, 3),
            "importance": round(_quality(item, site) * 100),
            "badges": ["new"] if row["dt"] >= six_hours_ago else [],
        })
    top_items.sort(key=lambda x: (x["heat_raw"], x["published_at"]), reverse=True)
    top_items = top_items[:24]
    return {
        "generated_at": _iso(now), "rule_version": RULE_VERSION, "protocol_version": PROTOCOL_VERSION,
        "schema_version": 2, "event_model": "research-event/v1",
        "window_hours": WINDOW_HOURS, "half_life_hours": HALF_LIFE_HOURS, "min_participants": MIN_PARTICIPANTS,
        "methodology": "传播热度与科学重要性分开：热度=独立来源时间衰减，每个来源只计一次；重要性取上游证据/编辑质量信号。事件身份优先 DOI/PMID/NCT/arXiv/GitHub，其次完全相同规范化标题，最后才使用高阈值题名相似度（≥3个显著词且 Jaccard≥0.30 或覆盖率≥0.52；过滤年份与通用行业词）；不合并仅共享少量热词/年份的报道。",
        "clusters": clusters[:max_clusters], "top_items": top_items,
        "channel_mix": dict(sorted(channel_mix.items(), key=lambda kv: (-kv[1], kv[0]))),
        "stats": {"candidate_items": len(recent), "clusters": len(clusters), "shown": min(len(clusters), max_clusters),
                  "multi_channel_clusters": sum(1 for c in clusters if len(c["channels"]) >= 2),
                  "channels_active": len(channel_mix), "top_items": len(top_items),
                  "with_versions": sum(1 for c in clusters if c["version_count"] > 1)},
    }


def _empty(now: datetime) -> dict[str, Any]:
    return {"generated_at": _iso(now), "rule_version": RULE_VERSION, "protocol_version": PROTOCOL_VERSION, "schema_version": 2,
            "event_model": "research-event/v1", "window_hours": WINDOW_HOURS, "half_life_hours": HALF_LIFE_HOURS,
            "min_participants": MIN_PARTICIPANTS, "methodology": "", "clusters": [], "top_items": [], "channel_mix": {},
            "stats": {"candidate_items": 0, "clusters": 0, "shown": 0, "multi_channel_clusters": 0, "channels_active": 0, "top_items": 0, "with_versions": 0}}


def _concept_hints(text: str) -> list[str]:
    # Domain-neutral concept hints shared by both upstream publishers.
    concepts = []
    rules = [(r"大模型|大语言模型|large language|\bllm\b|gpt|foundation model|基础模型", "llm"),
             (r"肿瘤|癌|cancer|oncol", "oncology"), (r"心血管|心脏|cardio|heart|stroke|卒中", "cardiology"),
             (r"神经|脑|neuro|brain|alzheimer", "neuroscience"), (r"蛋白|抗体|protein|antibod|alphafold", "protein"),
             (r"多组学|单细胞|genom|transcriptom|omics|single-cell", "omics"), (r"临床试验|trial|randomi[sz]ed", "trial"),
             (r"指南|共识|guideline", "guideline"), (r"医学影像|radiolog|imaging|\bct\b|\bmri\b|病理", "imaging")]
    for re_s, c in rules:
        if re.search(re_s, text or "", re.I):
            concepts.append(c)
    return concepts
