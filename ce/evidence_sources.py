"""文献索引及监管公开数据。按源分开计数，保留原始编号和原文链接。"""
from __future__ import annotations

import re
from datetime import datetime, timedelta
from functools import partial
from threading import BoundedSemaphore
from urllib.parse import urlencode

from .config import iso, parse_iso
from .news_sources import _clean, _fetch_one

EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
EPMC_LIMIT = BoundedSemaphore(2)
# 限制在有摘要的 MED 记录，不把预印本或临床前研究混入试验结果。
EPMC_SEARCHES = {
    "epmc_rct": ("随机对照试验", 'PUB_TYPE:"Randomized Controlled Trial"'),
    "epmc_phase3": ("Ⅲ 期临床研究", 'PUB_TYPE:"Clinical Trial, Phase III"'),
    "epmc_review": ("系统综述与荟萃分析", '(PUB_TYPE:"Systematic Review" OR PUB_TYPE:"Meta-Analysis") AND (TITLE_ABS:patients OR TITLE_ABS:clinical)'),
    "epmc_cochrane": ("Cochrane 综述", 'JOURNAL:"The Cochrane Database of Systematic Reviews" AND PUB_TYPE:"Systematic Review"'),
}
EMA_FEEDS = {
    "ema_opinion": ("新药与审评意见", "https://www.ema.europa.eu/en/new-human-medicine-new.xml"),
    "ema_epar": ("人用药品评估报告更新", "https://www.ema.europa.eu/en/human-medicine-new.xml"),
}
FDA_ENDPOINT = "https://api.fda.gov/drug/"


def europe_pmc(session, now, *, sid, label, query, journal=False):
    from .catalog_feeds import CLINICAL_STUDY_RE, RESEARCH_NOISE_RE, is_blocked_item

    begin = (now - timedelta(days=120)).date()
    if journal:
        query += " AND (TITLE_ABS:patients OR TITLE_ABS:clinical OR TITLE_ABS:cohort OR TITLE_ABS:diagnosis OR TITLE_ABS:guidelines OR TITLE_ABS:trial)"
    params = {
        "query": f"SRC:MED AND HAS_ABSTRACT:Y AND FIRST_PDATE:[{begin} TO {now.date()}] AND ({query}) sort_date:y",
        "format": "json", "resultType": "core", "pageSize": 15 if journal else 24,
    }
    with EPMC_LIMIT:
        response = session.get(EPMC, params=params, timeout=(6, 22))
        response.raise_for_status()
        payload = response.json()
    if not isinstance(payload.get("hitCount"), int) or not isinstance(payload.get("resultList"), dict):
        raise ValueError("Europe PMC 返回格式异常")
    if not payload["hitCount"]:
        raise ValueError("Europe PMC 近 120 天未检出匹配记录")
    rows = []
    for rec in payload["resultList"].get("result") or []:
        pmid = str(rec.get("pmid") or "")
        title = _clean(rec.get("title"), 580)
        abstract = _clean(rec.get("abstractText"), 4800)
        pub = parse_iso(rec.get("firstPublicationDate"))
        types = [str(v).lower() for v in (rec.get("pubTypeList") or {}).get("pubType", [])]
        venue = ((rec.get("journalInfo") or {}).get("journal") or {}).get("title") or rec.get("journalTitle")
        if not (pmid.isdigit() and title and abstract and pub and venue and rec.get("source") == "MED"):
            continue
        if pub > now or RESEARCH_NOISE_RE.search(title) or re.search(r"\b(?:study protocol|protocol for|protocol of|withdrawn)\b", title, re.I):
            continue
        if {"retracted publication", "published erratum", "retraction of publication", "editorial", "comment", "expression of concern"} & set(types):
            continue
        if journal and not CLINICAL_STUDY_RE.search(f"{title} {abstract}"):
            continue
        if venue.lower() == "plos one" or venue.lower().startswith("frontiers in "):
            continue
        row = {
            "source": sid, "source_name": f"Europe PMC · {label}", "source_kind": "literature_index",
            "external_id": f"pmid:{pmid}", "item_type": "research", "title": title, "abstract": abstract,
            "authors": [a.get("fullName") for a in (rec.get("authorList") or {}).get("author", [])[:12] if a.get("fullName")],
            "venue": venue, "organization": venue, "published_at": iso(pub), "updated_at": iso(pub),
            "url": f"https://europepmc.org/article/MED/{pmid}", "doi": rec.get("doi"), "pmid": pmid,
            "research_group": "journal", "research_label": "期刊研究" if journal else label,
            "meta": {"publication_types": types, "pmcid": rec.get("pmcid"), "index": "Europe PMC", "query": query},
        }
        if not is_blocked_item(row):
            rows.append(row)
        if len(rows) >= (2 if journal else 8):
            break
    return rows


def collect_ema(session, now, *, sid):
    label, url = EMA_FEEDS[sid]
    rows, err = _fetch_one({
        "id": sid, "name": f"EMA · {label}", "group_id": sid, "org": "European Medicines Agency",
        "group": "regulator", "url": url, "label": label, "item_type": "drug_news", "max_items": 12,
    }, now)
    if err:
        raise RuntimeError(err)
    for row in rows:
        row["source_kind"] = "regulator_news"
        row["news_label"] = "EMA 审评意见" if "Status: Opinion" in row["title"] else "EMA 评估报告更新"
        row["title"] = row["title"].replace("Human medicines European public assessment report (EPAR): ", "")
    return rows


def collect_fda(session, now, *, sid):
    recalls = sid == "fda_recall"
    endpoint = FDA_ENDPOINT + ("enforcement.json" if recalls else "drugsfda.json")
    params = {"sort": "report_date:desc", "limit": 12} if recalls else {
        "search": 'submissions.submission_status:AP AND submissions.submission_type:ORIG AND (application_number:NDA* OR application_number:BLA*)',
        "sort": "submissions.submission_status_date:desc", "limit": 80,
    }
    response = session.get(endpoint, params=params, timeout=(6, 28))
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload.get("results"), list):
        raise ValueError("openFDA 返回格式异常")
    rows = []
    for rec in payload["results"]:
        if recalls:
            number = rec.get("recall_number")
            if not number or not rec.get("product_description"):
                continue
            day = parse_iso(rec.get("report_date"))
            title = f"FDA recall {number} · {rec.get('classification') or ''} · {_clean(rec['product_description'], 155)}"
            text = " | ".join(_clean(rec[k], 750) for k in ("product_description", "reason_for_recall", "code_info",
                                                            "recalling_firm", "recall_initiation_date", "status") if rec.get(k))
            url = endpoint + "?" + urlencode({"search": f'recall_number:"{number}"'})
            label = "FDA 药品召回报告"
            meta = {"recall_number": number, "event_id": rec.get("event_id"), "classification": rec.get("classification")}
        else:
            number = str(rec.get("application_number") or "")
            if not re.fullmatch(r"(?:NDA|BLA)\d+", number):
                continue
            # openFDA 的查询条件可命中不同的子提交，要在同一条申请中复核状态与类别。
            originals = [s for s in rec.get("submissions", []) if s.get("submission_type") == "ORIG"
                         and s.get("submission_status") == "AP" and s.get("submission_status_date")]
            day = parse_iso(min((s["submission_status_date"] for s in originals), default=None))
            brands = list(dict.fromkeys(p["brand_name"] for p in rec.get("products", []) if p.get("brand_name")))
            if not brands or not day:
                continue
            title = f"Drugs@FDA · {', '.join(brands[:5])} · {number}"
            text = f"Original application approval · {number} · {day.date()} · {rec.get('sponsor_name') or ''}"
            url = "https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo=" + number[3:]
            label = "FDA 原始申请批准"
            meta = {"application_number": number, "sponsor": rec.get("sponsor_name")}
        if not day or not now - timedelta(days=120) <= day <= now:
            continue
        rows.append({
            "source": sid, "source_name": label, "source_kind": "regulator_news", "external_id": f"{sid}:{number}",
            "item_type": "drug_news", "news_group": "regulator", "news_label": label, "title": title,
            "abstract": text, "organization": "U.S. FDA", "venue": "openFDA", "published_at": iso(day),
            "updated_at": iso(day), "url": url, "meta": meta,
        })
    return sorted(rows, key=lambda x: x["published_at"], reverse=True)[:8]


def source_definitions():
    for sid, (label, query) in EPMC_SEARCHES.items():
        yield {"id": sid, "name": "Europe PMC · " + label, "kind": "literature_index",
               "homepage": "https://europepmc.org/", "method": f"近 120 天 MED 记录中有摘要的{label}，每次最多 8 条",
               "fetcher": partial(europe_pmc, sid=sid, label=label, query=query), "interval_minutes": 180}
    for sid, (label, url) in EMA_FEEDS.items():
        yield {"id": sid, "name": "EMA · " + label, "kind": "regulator_news", "homepage": url,
               "method": "EMA 人用药品 RSS，以条目更新时间排序。审评意见与批准状态分别标注。",
               "fetcher": partial(collect_ema, sid=sid), "interval_minutes": 360}
    for sid, label, endpoint in [("fda_recall", "药品召回报告", "enforcement"), ("fda_approval", "原始申请批准", "drugsfda")]:
        yield {"id": sid, "name": "FDA · " + label, "kind": "regulator_news",
               "homepage": f"https://open.fda.gov/apis/drug/{endpoint}/", "method": f"openFDA · {label}，近 120 天，每次最多 8 条",
               "fetcher": partial(collect_fda, sid=sid), "interval_minutes": 360}
