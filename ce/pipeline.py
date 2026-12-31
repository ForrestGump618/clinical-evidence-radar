from __future__ import annotations

import hashlib
import json
import re
import shutil
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable

from .assess import assess_and_attach
from .evidence_sources import source_definitions
from .records import item_id, merge_records, link_trials, select_priorities
from .catalog_feeds import CATALOG_SOURCE_DEFS
from .hotscore import build_hot_ranking
from .protocol_v2 import enrich_items
from .publisher_extras import publish_extras
from .config import (BEIJING, SITE_DESCRIPTION, SITE_NAME, SITE_SUBTITLE, SITE_TITLE, SITE_URL, VERSION,
                     iso, local_dt, parse_iso, read_json, write_json)
from .conferences import CONFERENCES, CONFERENCE_MAP
from .news_sources import collect_drug_regulators, collect_pharma_news, collect_tech_blogs, collect_wechat_trials
from .sources import (collect_asco_post_conferences, collect_china_guidelines, collect_ctgov_china, collect_ctis_trials,
                      collect_guidelines_authoritative, collect_guidelines_broad, collect_trial_ongoing,
                      collect_trial_results, make_session)
from .taxonomy import SPECIALTIES, SPECIALTY_MAP, classify_specialty, specialty_meta

SOURCE_DEFS: list[dict[str, Any]] = [
    {"id": "ctgov_results", "name": "ClinicalTrials.gov · 近期结果", "kind": "trial_registry", "homepage": "https://clinicaltrials.gov/",
     "method": "ClinicalTrials.gov API v2：II/III 期、已公开结果，按结果首次发布日期倒序", "fetcher": collect_trial_results},
    {"id": "ctgov_ongoing", "name": "ClinicalTrials.gov · 关键在研试验", "kind": "trial_registry", "homepage": "https://clinicaltrials.gov/",
     "method": "ClinicalTrials.gov API v2：III 期、招募中/进行中、入组≥80 的关键试验", "fetcher": collect_trial_ongoing},
    {"id": "pubmed_guidelines", "name": "PubMed · 最新临床指南", "kind": "guideline_index", "homepage": "https://pubmed.ncbi.nlm.nih.gov/",
     "method": "PubMed E-utilities：近 120 天 guideline / practice guideline / consensus 文献", "fetcher": collect_guidelines_broad},
    {"id": "pubmed_authoritative_guidelines", "name": "PubMed · 权威机构指南", "kind": "guideline_index", "homepage": "https://pubmed.ncbi.nlm.nih.gov/",
     "method": "PubMed E-utilities：WHO、NICE、USPSTF、CDC、ASCO、ESMO、ACC/AHA、ESC、KDIGO、IDSA 等机构近 150 天指南/共识", "fetcher": collect_guidelines_authoritative},
    {"id": "ctis_trials", "name": "EU CTIS · 欧盟临床试验信息系统", "kind": "trial_registry", "homepage": "https://euclinicaltrials.eu/",
     "method": "EU CTIS 公开只读检索 API：III 期、近 300 天更新、已授权/评估中的欧盟试验", "fetcher": collect_ctis_trials},
    {"id": "ctgov_china", "name": "ClinicalTrials.gov · 中国地区关键试验", "kind": "trial_registry", "homepage": "https://clinicaltrials.gov/",
     "method": "ClinicalTrials.gov API v2：III 期、含中国地区研究中心、入组≥100 的关键试验", "fetcher": collect_ctgov_china},
    {"id": "pubmed_china_guidelines", "name": "PubMed · 中国指南与共识", "kind": "guideline_index", "homepage": "https://pubmed.ncbi.nlm.nih.gov/",
     "method": "PubMed E-utilities：近 180 天与中国机构/全国指南相关的 guideline、practice guideline、consensus", "fetcher": collect_china_guidelines},
    {"id": "asco_post_conferences", "name": "The ASCO Post · 会议报告", "kind": "conference_news", "homepage": "https://ascopost.com/",
     "method": "The ASCO Post RSS：ASH、SABCS、ASCO、ESMO 等主要肿瘤学会议的研究报告", "fetcher": collect_asco_post_conferences},
    {"id": "pharma_news", "name": "药企与产业资讯", "kind": "industry_news", "homepage": "https://www.astrazeneca.com/media-centre.html",
     "method": "公开 RSS：AstraZeneca 官方新闻中心、PR Newswire Health、Endpoints News、BioPharma Dive、GEN、Labiotech、PharmaTimes、Pharmaceutical Business Review；聚焦药企临床进展、新药管线与合作", "fetcher": collect_pharma_news},
    {"id": "drug_regulators", "name": "新药审评与监管动态", "kind": "regulator_news", "homepage": "https://www.gov.uk/government/organisations/medicines-and-healthcare-products-regulatory-agency",
     "method": "公开 RSS/Atom：英国 MHRA 药品监管新闻、美国 CDC Newsroom；按药物、疫苗、审批与临床试验关键词筛选", "fetcher": collect_drug_regulators},
    {"id": "tech_blogs", "name": "技术博客 · 临床与医学 AI", "kind": "tech_blog", "homepage": "https://deepmind.google/discover/blog/",
     "method": "公开 RSS/Atom：Google DeepMind、Google Research、Microsoft Research、Hugging Face、NVIDIA、AWS ML、GitHub AI、BAIR、Simon Willison、Latent Space、MIT Technology Review（Biotech/AI）；按临床、药物、患者、医学等关键词筛选", "fetcher": collect_tech_blogs},
    {"id": "wechat_clinical", "name": "微信公众号 · 临床研究解读", "kind": "wechat_media", "homepage": "https://wechat2rss.xlab.app/list/all/",
     "method": "公开 Wechat2RSS 镜像：上海器审、阿司匹林42195米、胡大一谈医说病及机器之心、量子位、新智元、PaperWeekly、集智俱乐部、腾讯/字节/阿里/小米技术、Datawhale；仅保留与临床试验、新药、审批和疗效相关的解读", "fetcher": collect_wechat_trials},
]
SOURCE_DEFS.extend(source_definitions())
SOURCE_DEFS.extend(CATALOG_SOURCE_DEFS)


def _source_meta(d: dict[str, Any]) -> dict[str, Any]:
    return {k: d[k] for k in ("id", "name", "kind", "homepage", "method")}


def fetch_all(now: datetime, verbose: bool = True, previous_health: list[dict[str, Any]] | None = None) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    prev_by_id = {x.get("id"): x for x in (previous_health or []) if isinstance(x, dict)}
    due_defs: list[dict[str, Any]] = []
    skipped: dict[str, tuple[list[dict[str, Any]], dict[str, Any]]] = {}
    for defn in SOURCE_DEFS:
        interval = int(defn.get("interval_minutes") or 0)
        if not interval:
            due_defs.append(defn)
            continue
        prev = prev_by_id.get(defn["id"], {})
        # 采集方法有变更时，允许立即试用新增的补采通道。
        until = parse_iso(prev.get("quarantine_until")) if prev.get("method") == defn.get("method") else None
        if prev.get("status") in ("degraded", "error") and until and until > now:
            skipped[defn["id"]] = ([], {"status": "degraded", "fetched": 0, "error": prev.get("error", ""), "duration_ms": 0,
                                        "skipped": True, "last_attempt_at": prev.get("last_attempt_at") or iso(now),
                                        "consecutive_failures": int(prev.get("consecutive_failures") or 1),
                                        "quarantine_until": prev.get("quarantine_until")})
            continue
        due = True
        if prev.get("status") not in ("degraded", "error"):
            last = parse_iso(prev.get("last_attempt_at"))
            if last:
                due = (now - last).total_seconds() >= max(0, interval * 60 - 600)
            elif defn.get("catalog"):
                slots = max(1, min(8, interval // 10))
                phase = int(hashlib.sha1(defn["id"].encode("utf-8")).hexdigest()[:8], 16) % slots
                due = (int(now.timestamp()) // 600) % slots == phase
        if not due:
            status = prev.get("status") or "pending"
            skipped[defn["id"]] = ([], {"status": status, "fetched": 0, "error": "", "duration_ms": 0, "skipped": True,
                                        "last_attempt_at": prev.get("last_attempt_at") or "",
                                        "consecutive_failures": int(prev.get("consecutive_failures") or 0),
                                        "quarantine_until": prev.get("quarantine_until") or ""})
            continue
        due_defs.append(defn)

    def run(defn: dict[str, Any]) -> tuple[str, list[dict[str, Any]], dict[str, Any]]:
        started = time.monotonic()
        try:
            s = make_session()
            try:
                rows = defn["fetcher"](s, now)
            finally:
                s.close()
            fallback = any((row.get("meta") or {}).get("index") == "Europe PMC" for row in rows) and defn.get("catalog")
            return defn["id"], rows, {"status": "ok", "fallback": "Europe PMC" if fallback else "", "fetched": len(rows), "error": "", "duration_ms": int((time.monotonic() - started) * 1000), "last_attempt_at": iso(now)}
        except Exception as exc:
            msg = f"{type(exc).__name__}: {str(exc)[:180]}"
            return defn["id"], [], {"status": "error", "fetched": 0, "error": msg, "duration_ms": int((time.monotonic() - started) * 1000), "last_attempt_at": iso(now)}
    results: dict[str, tuple[list[dict[str, Any]], dict[str, Any]]] = dict(skipped)
    with ThreadPoolExecutor(max_workers=8) as ex:
        futures = [ex.submit(run, d) for d in due_defs]
        for f in as_completed(futures):
            sid, rows, info = f.result()
            results[sid] = (rows, info)
            if verbose:
                print(f"[ce] {sid}: {info['status']} {info['fetched']} records ({info['duration_ms']}ms)" + (f" {info['error']}" if info["error"] else ""), flush=True)
    all_rows: list[dict[str, Any]] = []
    health: list[dict[str, Any]] = []
    for d in SOURCE_DEFS:
        rows, info = results.get(d["id"], ([], {"status": "error", "fetched": 0, "error": "no result", "duration_ms": 0, "last_attempt_at": iso(now)}))
        if d.get("interval_minutes") and info.get("status") == "error":
            prev = prev_by_id.get(d["id"], {})
            failures = int(prev.get("consecutive_failures") or 0) + 1
            detail = info.get("error") or ""
            hard = bool(re.search(r"\b(?:401|403|404|410)\b", detail)) or "Forbidden" in detail
            info = {**info, "status": "degraded", "consecutive_failures": failures,
                    "quarantine_until": iso(now + timedelta(hours=24 if hard else 1))}
            if verbose:
                print(f"[ce] {d['id']}: degraded ({detail[:120]}) retry after {info['quarantine_until']}", flush=True)
        if info.get("skipped"):
            info["fallback"] = prev_by_id.get(d["id"], {}).get("fallback", "")
        all_rows.extend(rows)
        health.append({**_source_meta(d), **info, "count": info["fetched"]})
    return all_rows, health


def normalize_and_merge(raw: list[dict[str, Any]], *, seen_prev: dict[str, Any], now: datetime) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for item in merge_records(raw, seen_prev.get("items") or {}, now):
        text = "\n".join([item.get("title") or "", item.get("title") or "", item.get("summary_en") or "", item.get("abstract") or "",
                          " ".join(item.get("conditions") or []), " ".join(item.get("interventions") or []),
                          item.get("venue") or "", item.get("organization") or ""])
        if item.get("item_type") == "conference" and (item.get("conference") or {}).get("field") in SPECIALTY_MAP:
            sid, conf = (item.get("conference") or {})["field"], 0.95
        else:
            sid, conf = classify_specialty(text)
        item["specialty_id"] = sid
        item["specialty_confidence"] = conf
        item.update({k: v for k, v in specialty_meta(sid).items() if k in ("name", "short", "color")})
        item["specialty_name"] = item.pop("name")
        item["specialty_short"] = item.pop("short")
        item["specialty_color"] = item.pop("color")
        out.append(item)
    out.sort(key=lambda x: (x.get("published_at") or "", x.get("id") or ""), reverse=True)
    link_trials(out)
    return out


def build_snapshot(now: datetime, *, raw_items: list[dict[str, Any]], health: list[dict[str, Any]], previous_seen: dict[str, Any],
                   previous_health: list[dict[str, Any]], archive_dir: Path, verbose: bool = True) -> dict[str, Any]:
    items = normalize_and_merge(raw_items, seen_prev=previous_seen, now=now)
    assess_counts = assess_and_attach(items, archive_dir)
    prev_h = {x.get("id"): x for x in previous_health or [] if isinstance(x, dict)}
    now_s = iso(now)
    retained = {}
    for item in items:
        for source in {s.get("source") for s in item["sources"]}:
            retained[source] = retained.get(source, 0) + 1
    # 增量重建沿用抓取状态，来源名称和说明始终以当前配置为准。
    source_defs = {d["id"]: d for d in SOURCE_DEFS}
    for s in health:
        if s["id"] in source_defs:
            s.update(_source_meta(source_defs[s["id"]]))
        s["retained"] = retained.get(s["id"], 0)
        prev = prev_h.get(s["id"], {})
        s["last_success_at"] = now_s if s["status"] == "ok" and not s.get("skipped") else prev.get("last_success_at")
        s["last_attempt_at"] = s.get("last_attempt_at") or (prev.get("last_attempt_at") if s.get("skipped") else now_s)
    errors = [{"source": s["id"], "name": s["name"], "error": s["error"]} for s in health if s["status"] == "error" and s.get("error")]
    degraded_health = [
        {"source": s["id"], "name": s["name"], "error": s.get("error", ""), "retry_after": s.get("quarantine_until", "")}
        for s in health if s["status"] == "degraded"
    ]
    status = "ok" if not errors and not degraded_health else ("partial" if items else "failed")
    # specialty stats
    spec_meta: list[dict[str, Any]] = []
    all_specs = [{**s} for s in SPECIALTIES] + [{"id": "general", "name": "综合 / 其他", "short": "综合", "color": "#64748b"}]
    for s in all_specs:
        pool = [i for i in items if i.get("specialty_id") == s["id"]]
        pool_sorted = sorted(pool, key=lambda x: x.get("published_at") or "", reverse=True)
        spec_meta.append({
            "id": s["id"], "name": s["name"], "short": s["short"], "color": s["color"],
            "count": len(pool), "trials": sum(1 for x in pool if x.get("item_type") == "trial"),
            "guidelines": sum(1 for x in pool if x.get("item_type") == "guideline"),
            "high_value": sum(1 for x in pool if x.get("assessment", {}).get("evidence_value_level") in ("practice_changing", "high")),
            "today_count": sum(1 for x in pool if (parse_iso(x.get("first_seen_at")) or now).astimezone(BEIJING).date() == local_dt(now).date()),
            "latest_title": pool_sorted[0].get("assessment", {}).get("title_zh") or pool_sorted[0].get("title") if pool_sorted else "",
            "latest_at": pool_sorted[0].get("published_at") if pool_sorted else "",
        })
    covered = sum(1 for s in spec_meta if s["count"] > 0)
    trials = sum(1 for x in items if x.get("item_type") == "trial")
    guidelines = sum(1 for x in items if x.get("item_type") == "guideline")
    conferences = sum(1 for x in items if x.get("item_type") == "conference")
    drug_news = sum(1 for x in items if x.get("item_type") == "drug_news")
    commentary = sum(1 for x in items if x.get("item_type") == "commentary")
    research_count = sum(1 for x in items if x.get("item_type") == "research")
    tech_blog_count = sum(1 for x in items if x.get("commentary_group") == "tech_blog")
    wechat_count = sum(1 for x in items if x.get("commentary_group") == "wechat")
    with_results = sum(1 for x in items if x.get("item_type") == "trial" and (x.get("trial_results") or {}).get("has_results"))
    ai_items = [x for x in items if (x.get("assessment") or {}).get("status") == "ai"]
    high = sum(1 for x in ai_items if (x.get("assessment") or {}).get("evidence_value_level") in ("practice_changing", "high"))
    practice = sum(1 for x in ai_items if (x.get("assessment") or {}).get("evidence_value_level") == "practice_changing")
    new_yes = sum(1 for x in ai_items if (x.get("assessment") or {}).get("adds_new_evidence") == "yes")
    stats = {
        "total": len(items), "trials": trials, "guidelines": guidelines, "with_results": with_results,
        "conferences": conferences, "conference_meetings": len(CONFERENCES),
        "drug_news": drug_news, "commentary": commentary, "tech_blogs": tech_blog_count, "wechat_interpretations": wechat_count,
        "research": research_count, "sources_total": len(health),
        "sources_ok": sum(1 for s in health if s.get("status") == "ok"),
        "sources_degraded": sum(1 for s in health if s.get("status") == "degraded"),
        "sources_pending": sum(1 for s in health if s.get("status") == "pending"),
        "ongoing": sum(1 for x in items if (x.get("trial_results") or {}).get("ongoing")),
        "specialties_total": len(all_specs), "specialties_covered": covered,
        "ai_assessed": len(ai_items), "rule_preassessed": sum(1 for x in items if (x.get("assessment") or {}).get("status") == "rule"),
        "high_value": high, "practice_changing": practice, "new_evidence_yes": new_yes,
        "today": sum(1 for x in items if (parse_iso(x.get("first_seen_at")) or now).astimezone(BEIJING).date() == local_dt(now).date()),
    }
    material = json.dumps({
        "source_states": [(s["id"], s["status"], s.get("fallback") or "") for s in health],
        "items": [[x["id"], x.get("title"), x["sources"], x.get("pmid"), x.get("doi"), x.get("tracked_at"),
                   x.get("published_at"), x.get("updated_at"), x.get("specialty_id"), hashlib.sha1((x.get("abstract") or "").encode("utf-8")).hexdigest()[:8],
                   hashlib.sha1(json.dumps(x.get("trial_results") or {}, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:8],
                   (x.get("assessment") or {}).get("status"), (x.get("assessment") or {}).get("evidence_value_level"),
                   (x.get("assessment") or {}).get("evidence_value_score"), (x.get("assessment") or {}).get("clarity_level"),
                   (x.get("assessment") or {}).get("adds_new_evidence"), (x.get("assessment") or {}).get("title_zh"),
                   (x.get("assessment") or {}).get("summary_zh")] for x in items],
        # Exclude the calendar-day bucket ("today") so a quiet day rollover
        # never changes the content version or triggers a pointless deploy.
        "stats": {k: v for k, v in stats.items() if k != "today" and not k.startswith("sources_")},
    }, ensure_ascii=False, sort_keys=True)
    data_version = "v2-" + hashlib.sha1(material.encode("utf-8")).hexdigest()[:12]
    conferences_meta = []
    for conf in CONFERENCES:
        pool = [x for x in items if x.get("item_type") == "conference" and (x.get("conference") or {}).get("id") == conf["id"]]
        pool.sort(key=lambda x: x.get("published_at") or "", reverse=True)
        conferences_meta.append({**conf, "count": len(pool), "latest_title": ((pool[0].get("assessment") or {}).get("title_zh") or pool[0].get("title")) if pool else "",
                                 "latest_id": pool[0].get("id") if pool else ""})
    meta = {
        "site": {"name": SITE_NAME, "title": SITE_TITLE, "subtitle": SITE_SUBTITLE, "description": SITE_DESCRIPTION,
                 "version": VERSION, "data_version": data_version, "site_url": SITE_URL, "generated_at": now_s,
                 "generated_at_local": local_dt(now).strftime("%Y-%m-%d %H:%M"), "day": local_dt(now).strftime("%Y-%m-%d")},
        "stats": stats, "specialties": spec_meta, "source_health": health,
        "latest_run": {"status": status, "errors": errors, "degraded": degraded_health, "started_at": now_s, "duration_ms": 0, "ai_counts": assess_counts},
        "conferences": conferences_meta,
        "methodology": {
            "evidence": "Europe PMC 补充随机试验、Ⅲ 期研究、系统综述与 Cochrane 综述。openFDA 提供原始申请批准和药品召回，EMA 提供人用药品评估更新。临床试验来自 ClinicalTrials.gov API v2（全球结果/在研 + 中国地区关键试验）与 EU CTIS 欧盟临床试验信息系统；指南/共识来自 PubMed 近 120–180 天 guideline / practice guideline / consensus 文献，并优先纳入 WHO、NICE、USPSTF、CDC、ASCO、ESMO、ACC/AHA、ESC、KDIGO、IDSA 等权威机构及中国指南。会议报告来自 The ASCO Post RSS。药企动态、新药资讯与监管审批来自 AstraZeneca、PR Newswire Health、MHRA、CDC 及公开产业媒体 RSS；技术博客与微信公众号文章按临床、药物、试验关键词筛选，作为解读线索而非原始证据。",
            "ai": "AI 评估使用 DeepSeek 对公开登记/摘要与主要结局做结构化判断；仅作研究辅助，不替代系统评价、临床判断或正式指南解读。",
            "clarity": "结论明确性（clear/moderate/unclear/pending）评估现有结果是否足以回答预设问题；证据价值（practice_changing/high/moderate/low/insufficient）评估可能影响实践或指南的程度；新增证据（yes/no/uncertain）评估相对既有证据的增量。",
            "disclaimer": "本页面为临床研究信息追踪工具，不构成医疗建议；试验登记与会议/AI 评估不等同于同行评议全文或正式临床决策。",
        },
    }
    write_json(archive_dir / "history.json", {"version": 1, "updated_at": now_s, "items": {x["id"]: {
        "title": x.get("title"), "title_zh": (x.get("assessment") or {}).get("title_zh"), "item_type": x.get("item_type"),
        "specialty_id": x.get("specialty_id"), "published_at": x.get("published_at"), "first_seen_at": x.get("first_seen_at"),
        "organization": x.get("organization"), "nct_id": x.get("nct_id"), "pmid": x.get("pmid"), "doi": x.get("doi"),
        "url": x.get("url"), "evidence_value_score": (x.get("assessment") or {}).get("evidence_value_score"),
        "clarity_level": (x.get("assessment") or {}).get("clarity_level"), "adds_new_evidence": (x.get("assessment") or {}).get("adds_new_evidence"),
    } for x in items}}, indent=1)
    return {"items": items, "meta": meta, "now": now}


def save_state(data: dict[str, Any], *, state_dir: Path) -> None:
    now: datetime = data["now"]
    seen_path = state_dir / "seen.json"
    old = read_json(seen_path, {"version": 1, "items": {}})
    entries = dict(old.get("items") or {}) if isinstance(old, dict) else {}
    for it in data["items"]:
        prev = entries.get(it["id"]) or {}
        entries[it["id"]] = {"first_seen": prev.get("first_seen") or it.get("first_seen_at") or iso(now),
                             "last_seen": iso(now), "title": it.get("title"), "item_type": it.get("item_type")}
    # bounded seen memory; long-term history is in archive/history.json
    for iid in sorted(entries, key=lambda k: entries[k].get("last_seen") or "", reverse=True)[12000:]:
        entries.pop(iid, None)
    write_json(seen_path, {"version": 1, "updated_at": iso(now), "items": entries})
    write_json(state_dir / "heartbeat.json", {
        "last_run_at": iso(now), "last_run_local": local_dt(now).strftime("%Y-%m-%d %H:%M"),
        "status": data["meta"]["latest_run"]["status"], "total": len(data["items"]), "data_version": data["meta"]["site"]["data_version"],
    }, indent=2)


def _bucket(item_id: str) -> str:
    return (item_id[-2:] if len(item_id) >= 2 else "00").lower()


def _compact_item(x: dict[str, Any]) -> dict[str, Any]:
    """Card/list projection. Full abstracts live in the dedicated abstracts
    shards (and search index); detailed assessment/trial tables live in the
    per-bucket detail shards."""
    a = x.get("assessment") or {}
    tr = x.get("trial_results") or {}
    out: dict[str, Any] = {
        "id": x.get("id"), "item_type": x.get("item_type"), "title": x.get("title") or "",
        "published_at": x.get("published_at") or "", "organization": x.get("organization") or "",
        "venue": x.get("venue") or "", "source_name": x.get("source_name") or "",
        "specialty_id": x.get("specialty_id") or "general", "specialty_name": x.get("specialty_name") or "",
        "specialty_short": x.get("specialty_short") or "", "specialty_color": x.get("specialty_color") or "",
        "assessment": {
            "status": a.get("status") or "rule", "title_zh": a.get("title_zh") or "",
            "summary_zh": (a.get("summary_zh") or "")[:320],
            "clarity_level": a.get("clarity_level") or "pending",
            "evidence_value_level": a.get("evidence_value_level") or "insufficient",
            "evidence_value_score": a.get("evidence_value_score") or 0,
            "adds_new_evidence": a.get("adds_new_evidence") or "uncertain",
            "model": a.get("model") or "", "assessed_at": a.get("assessed_at") or "",
        },
        "summary_fallback": ((tr.get("outcome_line") or "") if x.get("item_type") == "trial" else (x.get("abstract") or ""))[:260],
    }
    # 与公开详情使用同一原文链接，慢网时无需等摘要和结果表下载完成。
    url = x.get("url")
    if isinstance(url, str) and url.startswith(("https://", "http://")):
        out["url"] = url
    itype = x.get("item_type")
    if itype == "trial":
        out.update({"phase_label": x.get("phase_label") or "", "status": x.get("status") or "",
                    "trial_results": {"has_results": bool(tr.get("has_results")), "ongoing": bool(tr.get("ongoing"))}})
    elif itype == "guideline":
        out["guideline"] = {"guideline_type": (x.get("guideline") or {}).get("guideline_type") or "临床指南"}
    elif itype == "conference":
        c = x.get("conference") or {}
        out["conference"] = {k: c.get(k) for k in ("id", "abbr", "name", "year", "org", "headline", "field") if c.get(k)}
    elif itype == "drug_news":
        out.update({"news_label": x.get("news_label") or "新药资讯", "news_group": x.get("news_group") or ""})
    elif itype == "commentary":
        out.update({"commentary_label": x.get("commentary_label") or "临床解读", "commentary_group": x.get("commentary_group") or ""})
    elif itype == "research":
        out.update({"research_label": x.get("research_label") or "期刊研究", "research_group": x.get("research_group") or "journal",
                    "organization": x.get("organization") or x.get("source_name") or ""})
    return out


def publish(data: dict[str, Any], *, dist_dir: Path, web_dir: Path, archive_dir: Path | None = None) -> None:
    data_dir = dist_dir / "data"
    dist_dir.mkdir(parents=True, exist_ok=True)
    if web_dir.exists():
        for entry in web_dir.iterdir():
            target = dist_dir / entry.name
            if entry.is_dir():
                if target.exists():
                    shutil.rmtree(target)
                shutil.copytree(entry, target)
            else:
                shutil.copy2(entry, target)
    items_public = []
    for x in data["items"]:
        y = dict(x)
        y.pop("summary_en", None)
        items_public.append(y)
    version = data["meta"]["site"]["data_version"]
    hot_meta = {s.get("id"): s for s in data["meta"].get("source_health") or [] if isinstance(s, dict)}
    hot = build_hot_ranking(items_public, data["now"], hot_meta, site="clinical")
    items_public = enrich_items(items_public, "clinical", hot, hot_meta)
    compact_by_id = {x["id"]: _compact_item(x) for x in items_public}

    # ---- v2 storage: versioned, paginated compact index + lazy shards ----
    for sub in ("index", "details", "abstracts", "archive"):
        p = data_dir / sub
        if p.exists():
            shutil.rmtree(p)
    page_size = 40
    latest = lambda x: ((x.get("published_at") or ""), x.get("id") or "")
    score = lambda x: (float((x.get("assessment") or {}).get("evidence_value_score") or 0), x.get("published_at") or "", x.get("id") or "")
    views: dict[str, list[dict[str, Any]]] = {}
    all_compact = list(compact_by_id.values())
    views["all-latest"] = sorted(all_compact, key=latest, reverse=True)
    views["all-score"] = sorted(all_compact, key=score, reverse=True)
    types = ("trial", "guideline", "conference", "drug_news", "commentary", "research")
    for t in types:
        rows = [c for c in all_compact if c.get("item_type") == t]
        views[f"type-{t}-latest"] = sorted(rows, key=latest, reverse=True)
        views[f"type-{t}-score"] = sorted(rows, key=score, reverse=True)
    spec_ids = [s["id"] for s in data["meta"].get("specialties") or []]
    for sid in spec_ids:
        rows = [c for c in all_compact if c.get("specialty_id") == sid]
        views[f"specialty-{sid}-latest"] = sorted(rows, key=latest, reverse=True)
        views[f"specialty-{sid}-score"] = sorted(rows, key=score, reverse=True)
    insight_groups = {
        "all": [c for c in all_compact if c.get("item_type") in ("drug_news", "commentary")],
        "drug_news": [c for c in all_compact if c.get("item_type") == "drug_news"],
        "tech_blog": [c for c in all_compact if c.get("commentary_group") == "tech_blog"],
        "wechat": [c for c in all_compact if c.get("commentary_group") == "wechat"],
    }
    for group, rows in insight_groups.items():
        views[f"insight-{group}-latest"] = sorted(rows, key=latest, reverse=True)
        views[f"insight-{group}-score"] = sorted(rows, key=score, reverse=True)
    written_views = []
    for view, rows in views.items():
        if not rows:
            continue
        pages = [rows[i:i + page_size] for i in range(0, len(rows), page_size)]
        for index, chunk in enumerate(pages, start=1):
            write_json(data_dir / "index" / view / f"{index}.json", {
                "view": view, "page": index, "page_size": page_size, "total_pages": len(pages),
                "total_items": len(rows), "generated_version": version, "items": chunk,
            })
        written_views.append(view)

    # Details & original abstracts are sharded by a two-character id bucket.
    details: dict[str, dict[str, Any]] = {}
    abstracts: dict[str, dict[str, str]] = {}
    for x in items_public:
        b = _bucket(x["id"])
        details.setdefault(b, {})[x["id"]] = x
        abstracts.setdefault(b, {})[x["id"]] = x.get("abstract") or ""
    for b, mapping in details.items():
        write_json(data_dir / "details" / f"{b}.json", mapping)
    for b, mapping in abstracts.items():
        write_json(data_dir / "abstracts" / f"{b}.json", mapping)

    # Search is lazy-loaded; it intentionally includes the full original
    # abstracts so original text stays searchable outside the detail page.
    search_docs = []
    for x in items_public:
        a = x.get("assessment") or {}
        search_docs.append({
            "id": x["id"], "item_type": x.get("item_type"), "title": x.get("title") or "",
            "identifiers": [v for v in [x.get("pmid"), x.get("doi"), x.get("nct_id"), *x.get("trial_refs", [])] if v],
            "tracked_at": x.get("tracked_at"), "changed_fields": x.get("changed_fields"),
            "published_at": x.get("published_at") or "",
            "title_zh": a.get("title_zh") or "", "summary_zh": a.get("summary_zh") or "",
            "abstract": x.get("abstract") or "", "organization": x.get("organization") or "",
            "venue": x.get("venue") or "", "conditions": x.get("conditions") or [],
            "interventions": x.get("interventions") or [], "specialty_name": x.get("specialty_name") or "",
            "specialty_short": x.get("specialty_short") or "", "specialty_id": x.get("specialty_id") or "general",
            "score": a.get("evidence_value_score") or 0, "status": a.get("status") or "rule",
        })
    write_json(data_dir / "search.json", {"version": version, "docs": search_docs})
    quick_fields = ("id", "item_type", "title", "title_zh", "published_at", "identifiers", "tracked_at",
                    "changed_fields", "organization", "venue", "specialty_id", "interventions", "conditions")
    quick_docs = [{k: x[k] for k in quick_fields if x.get(k)} for x in search_docs]
    write_json(data_dir / "quick.json", {"version": version, "docs": quick_docs})
    write_json(data_dir / "catalog.json", {"version": version, "items": compact_by_id})
    write_json(data_dir / "hot.json", {"version": version, **hot})

    home_high = sorted([c for c in all_compact if (c.get("assessment") or {}).get("status") == "ai"
                        and (c.get("assessment") or {}).get("evidence_value_level") in ("practice_changing", "high")],
                       key=score, reverse=True)
    priorities = select_priorities(home_high, data["now"]) or sorted(all_compact, key=latest, reverse=True)[:4]
    home = {
        "version": version, "priorities": priorities,
        "latest": sorted(all_compact, key=latest, reverse=True)[:8],
        "conferences": sorted([c for c in all_compact if c.get("item_type") == "conference"], key=latest, reverse=True)[:3],
        "insights": sorted([c for c in all_compact if c.get("item_type") in ("drug_news", "commentary")], key=latest, reverse=True)[:4],
    }
    write_json(data_dir / "home.json", home)
    archives = {}
    for x in items_public:
        month = (x.get("published_at") or "")[:7] or "unknown"
        archives.setdefault(month, []).append(compact_by_id[x["id"]])
    archive_index = []
    for month in sorted(archives, reverse=True):
        rows = sorted(archives[month], key=latest, reverse=True)
        write_json(data_dir / "archive" / f"{month}.json", {"month": month, "count": len(rows), "version": version, "items": rows})
        archive_index.append({"month": month, "count": len(rows), "path": f"./data/archive/{month}.json"})
    data["meta"]["storage"] = {
        "format": "v2", "page_size": page_size, "views": sorted(written_views),
        "index_base": "./data/index", "details_base": "./data/details", "abstracts_base": "./data/abstracts",
        "quick": "./data/quick.json", "search": "./data/search.json", "catalog": "./data/catalog.json", "home": "./data/home.json", "archives": archive_index,
        "hot": "./data/hot.json",
        "events": "./data/hot.json", "event_model": "research-event/v1", "protocol_version": "mednote-v2",
    }
    data["meta"]["schema_version"] = 2
    data["meta"]["protocol_version"] = "mednote-v2"
    write_json(data_dir / "items.json", items_public)
    publish_extras(site_key="clinical", dist_dir=dist_dir, site_url=SITE_URL, items=items_public, meta=data["meta"], now=data["now"], hot=hot, archive_dir=archive_dir, write_feed=True)
    write_json(data_dir / "meta.json", data["meta"], indent=1)
    # 首屏只传首屏需要的元数据，完整信源与会议日历在对应路由加载。
    shell = {k: data["meta"][k] for k in ("site", "stats", "specialties", "storage")}
    shell["latest_run"] = {"status": data["meta"]["latest_run"]["status"]}
    write_json(data_dir / "start.json", {**shell, "home": home})
    write_json(data_dir / "version.json", {"version": version, "generated_at_local": data["meta"]["site"]["generated_at_local"]})
    lines = [f"# {SITE_TITLE}（{SITE_SUBTITLE}）", "", SITE_DESCRIPTION, "", f"- 数据版本：{data['meta']['site']['data_version']}",
             f"- 更新时间：{data['meta']['site']['generated_at_local']}（北京时间）",
             f"- 记录：{data['meta']['stats']['total']}（试验 {data['meta']['stats']['trials']}，指南 {data['meta']['stats']['guidelines']}）",
             "- AI 评估仅作研究辅助，不构成医疗建议。", "", "## 最新记录", ""]
    labels = {"trial": "临床试验", "guideline": "临床指南", "research": "研究", "conference": "会议", "drug_news": "监管和药品资讯", "commentary": "解读"}
    for x in data["items"][:40]:
        a = x.get("assessment") or {}
        lines.append(f"- [{a.get('title_zh') or x.get('title')}]({x.get('url')}) — {x.get('specialty_name')} · {labels.get(x.get('item_type'), '研究动态')} · 证据价值 {a.get('evidence_value_score', '—')}/100")
    (dist_dir / "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (dist_dir / ".nojekyll").write_text("", encoding="utf-8")
