"""Static SEO pages, RSS, weekly report and visit-counter helpers shared by both radars.

The weekly report is independently configured through ``weekly_config.json`` at the
repository root and persisted in ``archive/weeklies.json`` so archive pages survive
the next GitHub Actions run.
"""
from __future__ import annotations

import html
import json
import re
import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote

WEEKLY_DEFAULTS = {
    "enabled": True,
    "timezone_offset_hours": 8,
    "lookback_days": 7,
    "max_items": 16,
    "max_per_group": 4,
    "max_events": 4,
    "include_events": True,
}

SITE_META = {
    "clinical": {
        "name": "临床证据雷达", "en": "Clinical Evidence Radar", "theme": "#0f766e", "soft": "#e9f6f3",
        "desc": "追踪关键临床试验结果与权威临床指南，按医学学科整理，并用可解释评分区分证据价值、确定性与临床意义。",
        "weekly_title": "临床证据周报",
    },
    "ai4s": {
        "name": "AI4S Medicine", "en": "医学 AI 研究索引", "theme": "#1d5da8", "soft": "#eaf3ff",
        "desc": "汇总公开期刊、预印本、在研临床试验与机构动态，按研究方向整理医学与临床研究中的 AI 进展。",
        "weekly_title": "AI4S 医学周报",
    },
}

CLINICAL_GROUPS = {"trial": "关键临床试验", "guideline": "临床指南与共识", "research": "研究证据", "conference": "会议前沿"}


def _esc(value: Any) -> str:
    return html.escape(str(value or ""), quote=True)


def _clean(value: Any, limit: int | None = None) -> str:
    text = html.unescape(str(value or ""))
    text = re.sub(r"<script[\s\S]*?</script>", " ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    if limit and len(text) > limit:
        text = text[: max(1, limit - 1)].rstrip() + "…"
    return text


def _parse_dt(value: Any) -> datetime | None:
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)
    except (ValueError, TypeError):
        return None


def _iso(dt: datetime | None) -> str:
    return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z") if dt else ""


def _safe_filename(raw_id: Any) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", str(raw_id or "item"))[:120] or "item"


def _jsonld(obj: dict[str, Any]) -> str:
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def _write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")


def _item_title(site_key: str, item: dict[str, Any]) -> str:
    if site_key == "clinical":
        return _clean((item.get("assessment") or {}).get("title_zh") or item.get("title") or "未命名记录")
    return _clean(item.get("title_zh") or (item.get("assessment") or {}).get("title_zh") or item.get("title") or "未命名记录")


def _item_summary(site_key: str, item: dict[str, Any]) -> str:
    if site_key == "clinical":
        raw = (item.get("assessment") or {}).get("summary_zh") or item.get("summary_fallback") or item.get("abstract") or ""
        return _clean(raw, 260)
    raw = item.get("summary_zh") or item.get("summary_cn") or item.get("key_finding") or item.get("abstract") or ""
    return _clean(raw, 260)


def _item_score(site_key: str, item: dict[str, Any]) -> float:
    try:
        if site_key == "clinical":
            a = item.get("assessment") or {}
            score = float(a.get("evidence_value_score") or 0)
            score += {"practice_changing": 12, "high": 7, "moderate": 2, "low": -6, "insufficient": -12}.get(a.get("evidence_value_level"), 0)
            if a.get("status") == "ai":
                score += 1.5
            if item.get("item_type") == "trial" and ((item.get("trial_results") or {}).get("has_results")):
                score += 3
            return max(0.0, score)
        score = float(item.get("editorial_score") or 0)
        if item.get("featured"):
            score += 3
        if item.get("item_type") == "paper":
            score += 2
        elif item.get("item_type") in ("preprint", "news"):
            score -= 2
        return max(0.0, score)
    except (TypeError, ValueError):
        return 0.0


def _score_label(site_key: str, item: dict[str, Any]) -> str:
    if site_key == "clinical":
        a = item.get("assessment") or {}
        labels = {"practice_changing": "可能改变实践", "high": "高证据价值", "moderate": "中等证据价值", "low": "有限证据价值", "insufficient": "信息不足"}
        base = labels.get(a.get("evidence_value_level"), "待评估")
        return base if a.get("status") == "ai" else f"{base} · 规则预评"
    if item.get("featured"):
        return "编辑精选"
    types = {"paper": "期刊论文", "preprint": "预印本", "trial": "临床试验", "news": "机构/产业动态", "repository": "开源项目"}
    return types.get(item.get("item_type"), item.get("study_type") or "研究记录")


def _item_group(site_key: str, item: dict[str, Any]) -> str:
    if site_key == "clinical":
        return CLINICAL_GROUPS.get(item.get("item_type"), "新药、监管与解读")
    tags = [str(x) for x in (item.get("tags") or []) if str(x).strip()]
    return _clean(item.get("track_name") or (tags[0] if tags else "") or item.get("study_type") or "研究进展", 24)


def _item_urls(site_url: str, item: dict[str, Any]) -> tuple[str, str]:
    iid = str(item.get("id") or "")
    return f"{site_url}#/item/{quote(iid, safe='')}", f"{site_url}items/{quote(_safe_filename(iid), safe='')}.html"


def _site_css(site_key: str) -> str:
    meta = SITE_META[site_key]
    return f"""
:root{{--ink:#162135;--muted:#5f6f84;--line:#dfe7f0;--card:#ffffff;--bg:#f4f7fb;--accent:{meta['theme']};--soft:{meta['soft']};}}
*{{box-sizing:border-box}}html{{-webkit-text-size-adjust:100%;background:var(--bg)}}body{{margin:0;color:var(--ink);background:var(--bg);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;font-size:15px;line-height:1.7;-webkit-font-smoothing:antialiased}}
a{{color:inherit}}a:hover{{color:var(--accent)}}.wrap{{width:min(100% - 32px,1020px);margin:0 auto}}
.top{{position:sticky;top:0;z-index:5;background:rgba(250,252,255,.86);backdrop-filter:blur(20px) saturate(170%);-webkit-backdrop-filter:blur(20px) saturate(170%);border-bottom:1px solid rgba(255,255,255,.75);box-shadow:0 1px 0 rgba(15,40,80,.06)}}
.top .wrap{{display:flex;align-items:center;justify-content:space-between;gap:14px;min-height:58px;flex-wrap:wrap;padding:7px 0}}
.brand{{display:flex;flex-direction:column;line-height:1.25;text-decoration:none}}.brand strong{{font-size:16px;letter-spacing:-.03em}}.brand small{{font-size:10px;color:var(--muted);letter-spacing:.08em;text-transform:uppercase}}
.nav{{display:flex;align-items:center;gap:6px;flex-wrap:wrap}}.nav a{{display:inline-flex;align-items:center;justify-content:center;height:30px;padding:0 11px;border:1px solid var(--line);border-radius:9px;background:rgba(255,255,255,.72);color:var(--muted);font-size:12px;text-decoration:none}}.nav a.active{{color:var(--accent);background:var(--soft);border-color:transparent;font-weight:650}}
.hero{{margin:22px 0 16px;padding:26px 28px;border:1px solid rgba(255,255,255,.85);border-radius:22px;background:linear-gradient(135deg,rgba(255,255,255,.93),rgba(255,255,255,.76)),var(--bg);box-shadow:0 8px 24px rgba(20,50,90,.06)}}
.eyebrow{{display:inline-block;font-size:10.5px;letter-spacing:.14em;color:var(--accent);font-weight:750}}.hero h1{{margin:8px 0 4px;font-size:clamp(24px,4vw,36px);line-height:1.22;letter-spacing:-.04em}}.range{{margin:0;color:var(--muted);font-size:12px}}.overview{{margin:14px 0 0;color:#33455d;max-width:760px}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px;margin-top:18px}}.stat{{padding:12px 14px;border:1px solid var(--line);border-radius:13px;background:#fff}}.stat b{{display:block;font-size:24px;line-height:1.15;font-variant-numeric:tabular-nums;color:var(--ink)}}.stat small{{display:block;margin-top:3px;font-size:10.5px;color:var(--muted)}}
.section{{margin:24px 0 0}}.section-head{{display:flex;align-items:baseline;justify-content:space-between;gap:12px;margin-bottom:10px}}.section-title{{font-size:17px;letter-spacing:-.02em;margin:0}}.section-count{{color:var(--muted);font-size:11px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,310px),1fr));gap:12px}}.card{{display:flex;flex-direction:column;padding:16px 17px 14px;border:1px solid var(--line);border-radius:17px;background:#fff;box-shadow:0 2px 10px rgba(20,50,90,.035);min-width:0}}.card:hover{{border-color:color-mix(in srgb,var(--accent) 34%,var(--line))}}
.card-meta{{display:flex;flex-wrap:wrap;align-items:center;gap:6px;font-size:10.5px;color:var(--muted)}}.pill{{display:inline-flex;align-items:center;justify-content:center;height:22px;padding:0 8px;border-radius:7px;background:var(--soft);color:var(--accent);font-size:10px;font-weight:650;line-height:1}}.pill.score{{background:#f1f5f9;color:#44546a}}
.card h3{{margin:8px 0 0;font-size:16px;line-height:1.45;letter-spacing:-.015em}}.card h3 a{{text-decoration:none}}.card p{{margin:7px 0 0;color:#516176;font-size:12.5px;line-height:1.65;display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden}}
.card-foot{{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;margin-top:auto;padding-top:12px;font-size:11px}}.links{{display:flex;gap:10px;flex-wrap:wrap}}.links a{{color:var(--accent);text-decoration:none;font-weight:600}}
.event{{display:flex;gap:12px;padding:14px 16px;border:1px solid var(--line);border-radius:16px;background:#fff;margin-top:9px}}.heat{{flex:none;width:64px;min-height:58px;display:flex;flex-direction:column;align-items:center;justify-content:center;border-radius:12px;background:var(--soft);color:var(--accent)}}.heat b{{font-size:20px;line-height:1.1}}.heat small{{font-size:9px;color:var(--muted)}}.event h3{{margin:0;font-size:15px}}.event p{{margin:4px 0 0;color:var(--muted);font-size:11.5px;line-height:1.6}}
.article{{margin:22px 0 18px;padding:26px 28px;border:1px solid rgba(255,255,255,.85);border-radius:22px;background:#fff;box-shadow:0 8px 24px rgba(20,50,90,.06)}}.article h1{{margin:8px 0 8px;font-size:clamp(24px,4vw,34px);line-height:1.3;letter-spacing:-.03em}}.meta{{display:flex;flex-wrap:wrap;gap:7px 14px;color:var(--muted);font-size:12px}}.article h2{{margin:22px 0 7px;font-size:16px}}.article p{{margin:8px 0;color:#33455d}}.abstract{{white-space:pre-wrap;overflow-wrap:anywhere}}.kv{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:8px;margin-top:12px}}.kv div{{padding:9px 11px;border:1px solid var(--line);border-radius:10px;background:var(--bg);font-size:12px}}.kv small{{display:block;color:var(--muted);font-size:10px;margin-bottom:2px}}
.dims{{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:8px;margin-top:9px}}.dim{{padding:9px 11px;border:1px solid var(--line);border-radius:10px;background:#fff}}.dim-row{{display:flex;justify-content:space-between;font-size:11.5px;font-weight:650}}.dim p{{margin:4px 0 0;font-size:10.5px;color:var(--muted)}}.dim-bar{{height:4px;border-radius:2px;background:#edf2f7;margin-top:6px;overflow:hidden}}.dim-bar i{{display:block;height:100%;background:var(--accent);border-radius:2px}}
.footer{{margin:24px 0 34px;padding-top:14px;border-top:1px solid var(--line);color:var(--muted);font-size:11px;display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;justify-content:space-between}}.visit{{display:inline-flex;align-items:center;gap:8px;flex-wrap:wrap}}.visit b{{font-variant-numeric:tabular-nums;color:var(--ink)}}.visit-fallback{{opacity:.72}}body:has(#busuanzi_value_site_pv:not(:empty)) .visit-fallback{{display:none}}
.archive-list{{display:flex;flex-wrap:wrap;gap:7px}}.archive-list a{{display:inline-flex;align-items:center;justify-content:center;height:29px;padding:0 10px;border:1px solid var(--line);border-radius:8px;background:#fff;font-size:11px;text-decoration:none}}.archive-list a.active{{background:var(--soft);color:var(--accent);border-color:transparent;font-weight:650}}
@media(max-width:620px){{.wrap{{width:min(100% - 22px,1020px)}}.hero,.article{{padding:18px 16px;border-radius:18px}}.nav a{{height:28px;padding:0 9px;font-size:11px}}.stats{{grid-template-columns:repeat(2,minmax(0,1fr))}}.card{{padding:14px}}.event{{padding:12px}}}}
@media print{{.top{{position:static;box-shadow:none}}.card,.hero,.article{{break-inside:avoid;box-shadow:none}}}}
"""


def _page(*, site_key: str, title: str, desc: str, canonical: str, body: str, jsonld: dict[str, Any] | None, site_url: str, top_nav: str) -> str:
    meta = SITE_META[site_key]
    nav = (
        f'<header class="top"><div class="wrap"><a class="brand" href="{_esc(site_url)}"><strong>{_esc(meta["name"])}</strong>'
        f'<small>{_esc(meta["en"])}</small></a><nav class="nav" aria-label="页面导航">{top_nav}</nav></div></header>'
    )
    footer = (
        '<footer class="footer"><div class="wrap" style="display:flex;flex-wrap:wrap;gap:8px 16px;justify-content:space-between;align-items:center">'
        f'<span>{_esc(meta["name"])} · {_esc(meta["en"])}</span><span class="visit" aria-label="访问统计">'
        '<span id="busuanzi_container_site_pv" style="display:none">总访问 <b id="busuanzi_value_site_pv"></b> 次</span>'
        '<span id="busuanzi_container_site_uv" style="display:none">访客 <b id="busuanzi_value_site_uv"></b> 人</span>'
        '<span class="visit-fallback">访问统计加载中…</span></span></div></footer>'
    )
    return (
        '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
        f'<title>{_esc(title)}</title><meta name="description" content="{_esc(desc)}"><meta name="robots" content="index,follow,max-image-preview:large">'
        f'<link rel="canonical" href="{_esc(canonical)}"><meta property="og:type" content="article"><meta property="og:title" content="{_esc(title)}">'
        f'<meta property="og:description" content="{_esc(desc)}"><meta property="og:url" content="{_esc(canonical)}"><meta property="og:site_name" content="{_esc(meta["name"])}">'
        f'<meta name="twitter:card" content="summary"><link rel="alternate" type="application/rss+xml" title="{_esc(meta["name"])} RSS" href="{_esc(site_url)}feed.xml">'
        f'<script async src="https://busuanzi.ibruce.info/busuanzi/2.3/busuanzi.pure.mini.js"></script>'
        f'<style>{_site_css(site_key)}</style>{_jsonld(jsonld) if jsonld else ""}</head><body>{nav}<main class="wrap">{body}</main>{footer}</body></html>'
    )


def _top_nav(site_url: str, active: str) -> str:
    items = [("home", site_url, "首页"), ("weekly", site_url + "weekly/", "周报"), ("rss", site_url + "feed.xml", "RSS")]
    return "".join(f'<a class="{"active" if key == active else ""}" href="{_esc(url)}">{label}</a>' for key, url, label in items)


def _render_item_page(site_key: str, item: dict[str, Any], site_url: str) -> str:
    title = _item_title(site_key, item)
    desc = _item_summary(site_key, item) or title
    original_url = str(item.get("url") or "")
    safe_original = original_url if re.match(r"^https?://", original_url, re.I) else ""
    app_url, canonical = _item_urls(site_url, item)
    published = _parse_dt(item.get("published_at") or item.get("first_seen_at"))
    updated = _parse_dt(item.get("updated_at") or item.get("last_seen_at") or item.get("published_at") or item.get("first_seen_at"))
    meta = SITE_META[site_key]
    source = _clean(item.get("organization") or item.get("source_name") or item.get("venue") or "")
    kind = _clean(item.get("study_type") or item.get("research_label") or item.get("news_label") or item.get("commentary_label") or item.get("item_type") or "")
    score = _item_score(site_key, item)
    score_label = _score_label(site_key, item)
    group = _item_group(site_key, item)
    tags = [str(t) for t in (item.get("tags") or []) if str(t).strip()][:8]
    identifiers = []
    if item.get("doi"):
        identifiers.append(("DOI", item.get("doi")))
    if item.get("pmid"):
        identifiers.append(("PMID", item.get("pmid")))
    if item.get("nct_id"):
        identifiers.append(("NCT", item.get("nct_id")))
    if item.get("arxiv_id"):
        identifiers.append(("arXiv", item.get("arxiv_id")))
    meta_html = [f'<span class="pill">{_esc(group)}</span>']
    if kind:
        meta_html.append(f'<span class="pill score">{_esc(kind)}</span>')
    if source:
        meta_html.append(f"<span>{_esc(source)}</span>")
    if published:
        meta_html.append(f"<span>发布 {_esc(published.strftime('%Y-%m-%d'))}</span>")
    kv = "".join(f"<div><small>{_esc(k)}</small>{_esc(v)}</div>" for k, v in identifiers)
    tags_html = " ".join(f'<span class="pill score">#{_esc(t)}</span>' for t in tags)
    dims = (item.get("evidence_dimensions") if site_key == "clinical" else item.get("quality_dimensions")) or (item.get("assessment") or {}).get("evidence_dimensions")
    dim_html = ""
    if isinstance(dims, dict) and dims:
        labels = {"methodology_quality": "方法学质量", "certainty_of_evidence": "证据确定性", "clinical_impact": "临床实践影响", "incremental_value": "证据增量", "applicability": "适用人群", "benefit_risk": "获益风险", "biomedical_relevance": "生物医学相关性", "evidence_signal": "证据强度信号", "novelty_recency_signal": "新近度信号", "reproducibility_signal": "开放与可复现信号", "technical_innovation": "技术创新性", "performance_gain": "性能增益", "deployment_cost": "部署成本"}
        rows = []
        for key, label in labels.items():
            value = dims.get(key)
            if not isinstance(value, dict):
                continue
            try:
                sc = None if value.get("score") is None else float(value.get("score"))
            except (TypeError, ValueError):
                sc = None
            if sc is None and not value.get("reason") and not value.get("basis"):
                continue
            reason = _clean(value.get("reason") or value.get("basis") or "")
            rows.append(f'<div class="dim"><div class="dim-row"><span>{_esc(label)}</span><b>{"未知" if sc is None else str(int(round(sc)))}</b></div><div class="dim-bar"><i style="width:{0 if sc is None else max(3, min(100, sc))}%"></i></div>{f"<p>{_esc(reason)}</p>" if reason else ""}</div>')
        if rows:
            dim_html = f'<h2>分项评估</h2><div class="dims">{"".join(rows)}</div>'
    abstract = _clean(item.get("abstract") or "", 6000)
    if not abstract:
        abstract = desc
    lead = _clean(((item.get("assessment") or {}).get("summary_zh") if site_key == "clinical" else item.get("key_finding")) or "", 500)
    updated_label = f"<span>更新 {_esc(updated.strftime('%Y-%m-%d'))}</span>" if updated else ""
    score_span = f"<span>评分 {score:.0f}</span>" if score else ""
    orig_title = _clean(item.get("title") or "")
    orig_html = f'<p style="margin:6px 0 0;color:#6b7b90;font-size:12px">原始标题：{_esc(orig_title)}</p>' if orig_title and orig_title not in title else ""
    lead_html = f'<h2>结论摘录</h2><p>{_esc(lead)}</p>' if lead and lead != desc else ""
    kv_html = f'<h2>标识与来源</h2><div class="kv">{kv}</div>' if kv else ""
    tags_block = f'<p style="margin-top:12px">{tags_html}</p>' if tags_html else ""
    original_link = f'<a class="pill" style="height:34px;padding:0 14px;text-decoration:none" href="{_esc(safe_original)}" target="_blank" rel="noopener">查看原始来源 ↗</a>' if safe_original else ""
    body = (
        f'<article class="article"><div class="meta">{"".join(meta_html)}</div><h1>{_esc(title)}</h1>{orig_html}'
        f'<div class="meta" style="margin-top:8px"><span class="pill score">{_esc(score_label)}</span>{score_span}{updated_label}</div>'
        f'<h2>核心摘要</h2><p>{_esc(desc)}</p>{lead_html}'
        f'<h2>原始摘要</h2><p class="abstract">{_esc(abstract)}</p>{dim_html}{kv_html}{tags_block}'
        f'<div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:20px">'
        f'<a class="pill" style="height:34px;padding:0 14px;text-decoration:none" href="{_esc(app_url)}">打开交互详情</a>{original_link}'
        f'<a class="pill score" style="height:34px;padding:0 14px;text-decoration:none" href="{_esc(site_url)}#/weekly">查看每周周报</a></div></article>'
    )
    desc_meta = _clean(desc, 160)
    lang = "zh-CN"
    ld_type = "NewsArticle" if item.get("item_type") in ("news", "drug_news", "commentary", "conference") else ("MedicalTrial" if item.get("item_type") == "trial" else "ScholarlyArticle")
    ld: dict[str, Any] = {"@context": "https://schema.org", "@type": ld_type, "headline": title[:110], "description": desc_meta, "url": canonical, "mainEntityOfPage": canonical, "datePublished": _iso(published), "dateModified": _iso(updated), "inLanguage": lang, "isAccessibleForFree": True, "publisher": {"@type": "Organization", "name": meta["name"], "url": site_url}}
    if source:
        ld["author"] = [{"@type": "Organization", "name": source}]
    if safe_original:
        ld["sameAs"] = safe_original
    if item.get("doi"):
        ld["identifier"] = {"@type": "PropertyValue", "propertyID": "DOI", "value": str(item.get("doi"))}
    if item.get("pmid"):
        ld["identifier"] = {"@type": "PropertyValue", "propertyID": "PMID", "value": str(item.get("pmid"))}
    return _page(site_key=site_key, title=f"{title} · {meta['name']}", desc=desc_meta, canonical=canonical, body=body, jsonld=ld, site_url=site_url, top_nav=_top_nav(site_url, "home"))


def _rss(site_key: str, site_url: str, items: list[dict[str, Any]], now: datetime) -> str:
    meta = SITE_META[site_key]
    ordered = sorted(items, key=lambda x: (x.get("published_at") or "", _item_score(site_key, x)), reverse=True)[:60]
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>', f'<title>{_esc(meta["name"])} · {_esc(meta["weekly_title"])}</title>', f'<link>{_esc(site_url)}</link>', f'<description>{_esc(meta["desc"])}</description>', '<language>zh-CN</language>', f'<lastBuildDate>{now.strftime("%a, %d %b %Y %H:%M:%S GMT")}</lastBuildDate>', f'<atom:link href="{_esc(site_url)}feed.xml" rel="self" type="application/rss+xml"/><ttl>60</ttl>']
    for item in ordered:
        title = _item_title(site_key, item)
        _, static_url = _item_urls(site_url, item)
        original = str(item.get("url") or "")
        pub = _parse_dt(item.get("published_at") or item.get("first_seen_at"))
        pubstr = pub.strftime("%a, %d %b %Y %H:%M:%S GMT") if pub else ""
        desc = _item_summary(site_key, item)
        original_line = f"原始链接：{original}" if original else ""
        lines += ["<item>", f"<title>{_esc(title)}</title>", f"<link>{_esc(static_url)}</link>", f'<guid isPermaLink="true">{_esc(static_url)}</guid>']
        if pubstr:
            lines.append(f"<pubDate>{pubstr}</pubDate>")
        lines += [f"<category>{_esc(_item_group(site_key, item))}</category>", f'<description><![CDATA[{desc}{chr(10)}{original_line}]]></description>', "</item>"]
    return "\n".join(lines + ["</channel></rss>"]) + "\n"


def _load_weekly_config() -> dict[str, Any]:
    cfg = dict(WEEKLY_DEFAULTS)
    path = Path(__file__).resolve().parents[1] / "weekly_config.json"
    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            cfg.update(loaded)
    except (OSError, ValueError):
        pass
    try:
        cfg["timezone_offset_hours"] = max(-12, min(14, int(cfg.get("timezone_offset_hours", 8))))
        cfg["lookback_days"] = max(1, min(31, int(cfg.get("lookback_days", 7))))
        cfg["max_items"] = max(1, min(60, int(cfg.get("max_items", 16))))
        cfg["max_per_group"] = max(1, min(15, int(cfg.get("max_per_group", 4))))
        cfg["max_events"] = max(0, min(20, int(cfg.get("max_events", 4))))
    except (TypeError, ValueError):
        cfg.update(WEEKLY_DEFAULTS)
    cfg["enabled"] = bool(cfg.get("enabled", True))
    cfg["include_events"] = bool(cfg.get("include_events", True))
    return cfg


def _week_info(now: datetime, cfg: dict[str, Any]) -> tuple[str, datetime, datetime, datetime]:
    tz = timezone(timedelta(hours=int(cfg["timezone_offset_hours"])))
    local_now = now.astimezone(tz)
    week_start_date = local_now.date() - timedelta(days=local_now.weekday())
    start_dt = datetime.combine(week_start_date, datetime.min.time(), tzinfo=tz)
    end_dt = min(local_now, start_dt + timedelta(days=7))
    iso = local_now.isocalendar()
    week_id = f"{iso.year}-W{iso.week:02d}"
    return week_id, start_dt, end_dt, local_now


def _intake_dt(item: dict[str, Any]) -> datetime | None:
    """The week an item belongs to is determined only by when it was first collected.

    A valid first_seen_at always wins, even when the publication date falls in another week;
    published_at is only a fallback for legacy records with no collection timestamp.
    This prevents boundary items from being counted in two weeks and prevents older items
    from leaking into a new week.
    """
    first = _parse_dt(item.get("first_seen_at") or item.get("first_seen"))
    return first if first is not None else _parse_dt(item.get("published_at"))


def _weekly_record(site_key: str, site_url: str, item: dict[str, Any]) -> dict[str, Any]:
    app_url, static_url = _item_urls(site_url, item)
    published = _parse_dt(item.get("published_at") or item.get("first_seen_at"))
    score = _item_score(site_key, item)
    return {
        "id": str(item.get("id") or ""), "title": _item_title(site_key, item), "original_title": _clean(item.get("title") or ""),
        "summary": _item_summary(site_key, item), "url": str(item.get("url") or ""), "app_url": app_url, "static_url": static_url,
        "source_name": _clean(item.get("source_name") or item.get("venue") or ""), "venue": _clean(item.get("venue") or ""),
        "published_at": _iso(published), "group": _item_group(site_key, item), "type": str(item.get("item_type") or ""),
        "score": round(score, 1), "score_label": _score_label(site_key, item), "tags": [str(t) for t in (item.get("tags") or []) if str(t).strip()][:4],
    }


def _build_weekly(site_key: str, site_url: str, items: list[dict[str, Any]], meta: dict[str, Any], now: datetime, hot: dict[str, Any] | None, cfg: dict[str, Any]) -> dict[str, Any]:
    week_id, start_dt, end_dt, local_now = _week_info(now, cfg)
    week_end = start_dt + timedelta(days=7)
    week_items: list[tuple[datetime, dict[str, Any]]] = []
    for it in items:
        for key in ("first_seen_at", "published_at"):
            dt = _parse_dt(it.get(key))
            if dt and start_dt <= dt < week_end:
                week_items.append((dt, it))
                break
    period = [it for _, it in week_items]
    if not period:
        recent_cutoff = now - timedelta(days=int(cfg["lookback_days"]))
        period = [it for it in items if (_parse_dt(it.get("published_at") or it.get("first_seen_at")) or datetime.min.replace(tzinfo=timezone.utc)) >= recent_cutoff]
    ranked = sorted(period, key=lambda it: (_item_score(site_key, it), it.get("published_at") or ""), reverse=True)
    selected: list[dict[str, Any]] = []
    group_counts: dict[str, int] = {}
    for it in ranked:
        group = _item_group(site_key, it)
        if group_counts.get(group, 0) >= int(cfg["max_per_group"]):
            continue
        selected.append(it)
        group_counts[group] = group_counts.get(group, 0) + 1
        if len(selected) >= int(cfg["max_items"]):
            break
    records = [_weekly_record(site_key, site_url, it) for it in selected]
    groups: dict[str, list[dict[str, Any]]] = {}
    order = list(CLINICAL_GROUPS.values()) + ["新药、监管与解读"] if site_key == "clinical" else []
    for rec in records:
        groups.setdefault(rec["group"], []).append(rec)
    if site_key == "clinical":
        group_keys = [g for g in order if g in groups] + [g for g in groups if g not in order]
    else:
        group_keys = sorted(groups, key=lambda g: (-len(groups[g]), g))
    sections = [{"name": name, "items": groups[name]} for name in group_keys]
    events = []
    if cfg.get("include_events") and hot:
        for c in (hot.get("clusters") or [])[: int(cfg["max_events"])]:
            rep = str(c.get("representative_id") or "")
            app_url, static_url = _item_urls(site_url, {"id": rep}) if rep else ("", "")
            events.append({"event_id": c.get("event_id") or c.get("id") or "", "title": _clean(c.get("title") or "", 180), "summary": _clean(c.get("summary") or "", 240), "heat": c.get("heat"), "importance": c.get("importance"), "participant_count": c.get("participant_count"), "update_count": c.get("update_count") or 0, "app_url": app_url, "static_url": static_url, "url": c.get("representative_url") or ""})
    sources = meta.get("source_health") if isinstance(meta.get("source_health"), list) else []
    start_date = start_dt.date().isoformat()
    end_date = (week_end - timedelta(days=1)).date().isoformat()
    stats = {"new_items": len(week_items), "total_items": len(items), "selected_items": len(records), "groups": len(sections), "events": len(events), "sources_total": len(sources), "sources_ok": sum(1 for s in sources if isinstance(s, dict) and s.get("status") == "ok")}
    site = SITE_META[site_key]
    domain_text = "学科与证据类型" if site_key == "clinical" else "研究方向"
    overview = f"{start_date} 至 {end_date}，新增公开记录 {len(week_items)} 条；周报从 {len(period)} 条本周候选中精选 {len(records)} 条，覆盖 {len(sections)} 个{domain_text}，整理 {len(events)} 个多来源事件。"
    return {"schema": "weekly-report-v1", "site": site_key, "site_name": site["name"], "site_en": site["en"], "week_id": week_id, "year": local_now.isocalendar().year, "week_number": local_now.isocalendar().week, "title": f"{site['weekly_title']} · {week_id}", "date_range": f"{start_date} — {end_date}", "start_date": start_date, "end_date": end_date, "generated_at": _iso(now), "overview": overview, "stats": stats, "sections": sections, "events": events, "config": {k: cfg[k] for k in WEEKLY_DEFAULTS}}


def _report_from_pool(site_key: str, site_url: str, items: list[dict[str, Any]], meta: dict[str, Any], now: datetime, hot: dict[str, Any] | None, cfg: dict[str, Any], week_id: str, start_dt: datetime, week_end: datetime, pool: dict[str, dict[str, Any]], new_count: int) -> dict[str, Any]:
    """Build the current week's report from the accumulated weekly pool (not only the latest snapshot)."""
    _, _, _, local_now = _week_info(now, cfg)
    ranked = sorted(pool.values(), key=lambda r: (float(r.get("score") or 0), r.get("published_at") or "", r.get("id") or ""), reverse=True)
    selected: list[dict[str, Any]] = []
    group_counts: dict[str, int] = {}
    for rec in ranked:
        group = str(rec.get("group") or "其他")
        if group_counts.get(group, 0) >= int(cfg["max_per_group"]):
            continue
        selected.append(rec)
        group_counts[group] = group_counts.get(group, 0) + 1
        if len(selected) >= int(cfg["max_items"]):
            break
    groups: dict[str, list[dict[str, Any]]] = {}
    for rec in selected:
        groups.setdefault(str(rec.get("group") or "其他"), []).append(rec)
    order = list(CLINICAL_GROUPS.values()) + ["新药、监管与解读"] if site_key == "clinical" else []
    if site_key == "clinical":
        group_keys = [g for g in order if g in groups] + [g for g in groups if g not in order]
    else:
        group_keys = sorted(groups, key=lambda g: (-len(groups[g]), g))
    sections = [{"name": name, "items": groups[name]} for name in group_keys]
    events = []
    if cfg.get("include_events") and hot:
        for c in (hot.get("clusters") or []):
            if len(events) >= int(cfg["max_events"]):
                break
            first_at = _parse_dt(c.get("first_at"))
            latest_at = _parse_dt(c.get("latest_at"))
            # Only events observed inside this weekly window; never carry last week's hot clusters over.
            if not ((first_at and start_dt <= first_at < week_end) or (latest_at and start_dt <= latest_at < week_end)):
                continue
            rep = str(c.get("representative_id") or "")
            app_url, static_url = _item_urls(site_url, {"id": rep}) if rep else ("", "")
            events.append({"event_id": c.get("event_id") or c.get("id") or "", "title": _clean(c.get("title") or "", 180), "summary": _clean(c.get("summary") or "", 240), "heat": c.get("heat"), "importance": c.get("importance"), "participant_count": c.get("participant_count"), "update_count": c.get("update_count") or 0, "app_url": app_url, "static_url": static_url, "url": c.get("representative_url") or ""})
    sources = meta.get("source_health") if isinstance(meta.get("source_health"), list) else []
    start_date = start_dt.date().isoformat()
    end_date = (week_end - timedelta(days=1)).date().isoformat()
    stats = {"new_items": max(int(new_count), len(pool)), "total_items": len(items), "selected_items": len(selected), "groups": len(sections), "events": len(events), "sources_total": len(sources), "sources_ok": sum(1 for s in sources if isinstance(s, dict) and s.get("status") == "ok")}
    site = SITE_META[site_key]
    domain_text = "学科与证据类型" if site_key == "clinical" else "研究方向"
    overview = f"{start_date} 至 {end_date}，本周累计收录 {stats['new_items']} 条；从当前候选池保留的 {len(pool)} 条中精选 {len(selected)} 条，覆盖 {len(sections)} 个{domain_text}，整理 {len(events)} 个多来源事件。"
    return {"schema": "weekly-report-v1", "site": site_key, "site_name": site["name"], "site_en": site["en"], "week_id": week_id, "year": local_now.isocalendar().year, "week_number": local_now.isocalendar().week, "title": f"{site['weekly_title']} · {week_id}", "date_range": f"{start_date} — {end_date}", "start_date": start_date, "end_date": end_date, "generated_at": _iso(now), "overview": overview, "stats": stats, "sections": sections, "events": events, "config": {k: cfg[k] for k in WEEKLY_DEFAULTS}}


def _render_weekly_page(site_key: str, site_url: str, report: dict[str, Any], archive_weeks: list[dict[str, Any]], is_latest: bool, prefix: str) -> str:
    meta = SITE_META[site_key]
    canonical = site_url + ("weekly/" if is_latest else f"weekly/{report['week_id']}/")
    card_prefix = prefix
    parts = [f'<section class="hero"><span class="eyebrow">WEEKLY REPORT · {_esc(report["week_id"])}</span><h1>{_esc(report["title"])}</h1><p class="range">{_esc(report["date_range"])} · 生成于 {_esc(report["generated_at"][:16].replace("T", " "))} UTC</p><p class="overview">{_esc(report["overview"])}</p><div class="stats">']
    st = report["stats"]
    for label, key in (("本周新增", "new_items"), ("周报精选", "selected_items"), ("覆盖方向/类型", "groups"), ("多来源事件", "events")):
        parts.append(f'<div class="stat"><b>{_esc(st.get(key, 0))}</b><small>{label}</small></div>')
    parts.append("</div></section>")
    for section in report.get("sections") or []:
        parts.append(f'<section class="section"><div class="section-head"><h2 class="section-title">{_esc(section["name"])}</h2><span class="section-count">{len(section["items"])} 条精选</span></div><div class="grid">')
        for it in section["items"]:
            item_href = _esc(card_prefix + "items/" + quote(_safe_filename(it["id"]), safe="") + ".html")
            app_link = f'<a href="{_esc(it.get("app_url") or "")}">交互阅读</a>' if it.get("app_url") else ""
            orig_link = f'<a href="{_esc(it.get("url") or "")}" target="_blank" rel="noopener">原文 ↗</a>' if it.get("url") else ""
            parts.append(
                f'<article class="card"><div class="card-meta"><span class="pill">{_esc(it["group"])}</span><span class="pill score">{_esc(it["score_label"])}</span><span>{_esc(it["source_name"])}</span></div>'
                f'<h3><a href="{item_href}">{_esc(it["title"])}</a></h3><p>{_esc(it["summary"])}</p>'
                f'<div class="card-foot"><span>{_esc((it.get("published_at") or "")[:10])}</span><span class="links"><a href="{item_href}">详情</a>{app_link}{orig_link}</span></div></article>'
            )
        parts.append("</div></section>")
    events = report.get("events") or []
    if events:
        parts.append('<section class="section"><div class="section-head"><h2 class="section-title">本周多来源事件</h2><span class="section-count">传播热度与重要性分开</span></div>')
        for ev in events:
            title = _esc(ev.get("title") or "研究事件")
            link = f'<a href="{_esc(prefix + "items/" + quote(_safe_filename(str(ev.get("app_url") or "").split("/")[-1]), safe="") + ".html")}">{title}</a>' if False else title
            parts.append(f'<article class="event"><div class="heat"><b>{float(ev.get("heat") or 0):.1f}</b><small>热度</small></div><div><h3>{title}</h3><p>{_esc(ev.get("summary") or "")}</p><p>{_esc(str(ev.get("participant_count") or 0))} 个独立来源 · 重要性 {_esc(str(ev.get("importance") if ev.get("importance") is not None else "—"))}{" · 更新 " + str(ev.get("update_count")) + " 次" if ev.get("update_count") else ""}</p></div></article>')
        parts.append("</section>")
    parts.append('<section class="section"><div class="section-head"><h2 class="section-title">往期周报</h2></div><div class="archive-list">')
    for w in archive_weeks:
        href = prefix + "weekly/" + ("" if is_latest and w["week_id"] == report["week_id"] else (w["week_id"] + "/" if not is_latest else "")) + "index.html"
        if is_latest and w["week_id"] != report["week_id"]:
            href = prefix + "weekly/" + w["week_id"] + "/index.html"
        if is_latest and w["week_id"] == report["week_id"]:
            href = prefix + "weekly/index.html"
        if not is_latest and w["week_id"] == report["week_id"]:
            href = prefix + "weekly/" + w["week_id"] + "/index.html"
        parts.append(f'<a class="{"active" if w["week_id"] == report["week_id"] else ""}" href="{_esc(href)}">{_esc(w["week_id"])} · {_esc(w.get("date_range") or "")}</a>')
    parts.append('</div><p class="range" style="margin-top:10px">周报独立配置：每期最多精选 ' + _esc(str(report["config"].get("max_items"))) + ' 条，每组最多 ' + _esc(str(report["config"].get("max_per_group"))) + ' 条；配置位于仓库 weekly_config.json。</p></section>')
    body = "".join(parts)
    ld = {"@context": "https://schema.org", "@type": "NewsArticle", "headline": report["title"], "description": report["overview"], "url": canonical, "mainEntityOfPage": canonical, "datePublished": report["start_date"], "dateModified": report["generated_at"], "inLanguage": "zh-CN", "isPartOf": {"@type": "Periodical", "name": meta["weekly_title"], "url": site_url + "weekly/"}}
    desc = _clean(report["overview"], 160)
    return _page(site_key=site_key, title=f"{report['title']} · {meta['name']}", desc=desc, canonical=canonical, body=body, jsonld=ld, site_url=site_url, top_nav=_top_nav(site_url, "weekly"))


def _sitemap(items: list[dict[str, Any]], reports: list[dict[str, Any]], site_url: str, now: datetime) -> str:
    entries: list[tuple[str, str, str, str]] = [(site_url, _iso(now), "daily", "1.0"), (site_url + "feed.xml", _iso(now), "daily", "0.8"), (site_url + "llms.txt", _iso(now), "weekly", "0.5")]
    for it in items:
        _, url = _item_urls(site_url, it)
        last = _iso(_parse_dt(it.get("updated_at") or it.get("published_at") or it.get("first_seen_at")) or now)
        entries.append((url, last, "monthly", "0.7"))
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    seen: set[str] = set()
    for loc, last, freq, prio in entries:
        if loc in seen:
            continue
        seen.add(loc)
        lines += ["<url>", f"<loc>{_esc(loc)}</loc>", f"<lastmod>{_esc(last)}</lastmod>", f"<changefreq>{freq}</changefreq>", f"<priority>{prio}</priority>", "</url>"]
    return "\n".join(lines + ["</urlset>"]) + "\n"


def publish_extras(*, site_key: str, dist_dir: Path, site_url: str, items: list[dict[str, Any]], meta: dict[str, Any], now: datetime, hot: dict[str, Any] | None = None, archive_dir: Path | None = None, write_feed: bool = True) -> dict[str, Any]:
    """Generate static crawlable item pages, weekly report pages, sitemap and robots.txt."""
    site_url = site_url.rstrip("/") + "/"
    meta_site = SITE_META[site_key]
    # 1) Static, crawlable item pages (with canonical / OG / JSON-LD).
    item_dir = dist_dir / "items"
    item_dir.mkdir(parents=True, exist_ok=True)
    for old in item_dir.glob("*.html"):
        try:
            old.unlink()
        except OSError:
            pass
    for item in items:
        if not item.get("id"):
            continue
        (item_dir / f"{_safe_filename(item['id'])}.html").write_text(_render_item_page(site_key, item, site_url), encoding="utf-8")
    # 2) Weekly report with independent config + persisted archive.
    cfg = _load_weekly_config()
    reports: dict[str, Any] = {}
    old_state: dict[str, Any] | None = None
    archive_path = (archive_dir / "weeklies.json") if archive_dir is not None else None
    if archive_path is not None:
        try:
            old_archive = json.loads(archive_path.read_text(encoding="utf-8"))
            if isinstance(old_archive, dict) and isinstance(old_archive.get("reports"), dict):
                reports.update(old_archive["reports"])
            if isinstance(old_archive, dict) and isinstance(old_archive.get("state"), dict):
                old_state = old_archive["state"]
        except (OSError, ValueError):
            pass
    weekly_summary: dict[str, Any] = {"enabled": cfg["enabled"], "generated": False}
    if cfg["enabled"]:
        week_id, start_dt, _, _ = _week_info(now, cfg)
        week_end = start_dt + timedelta(days=7)
        pool: dict[str, dict[str, Any]] = {}
        seen: set[str] = set()
        baseline_new = 0
        if isinstance(old_state, dict) and old_state.get("week_id") == week_id:
            for rec in old_state.get("pool") or []:
                if isinstance(rec, dict) and rec.get("id"):
                    pool[str(rec["id"])] = rec
            seen = {str(x) for x in (old_state.get("seen_ids") or [])}
        elif week_id in reports:
            # Migration from archive v1: preserve the selected snapshot before accumulating new items.
            prev = reports[week_id]
            for sec in prev.get("sections") or []:
                for rec in sec.get("items") or []:
                    if isinstance(rec, dict) and rec.get("id"):
                        pool[str(rec["id"])] = rec
                        seen.add(str(rec["id"]))
            baseline_new = int((prev.get("stats") or {}).get("new_items") or 0)
        # Cross-week boundary rule: assignment uses intake time (first_seen_at, else published_at)
        # only. Items from another week neither leak into this week nor move out of their original week.
        for item in items:
            intake = _intake_dt(item)
            if intake is None or not (start_dt <= intake < week_end):
                continue
            iid = str(item.get("id") or "")
            if not iid:
                continue
            pool[iid] = _weekly_record(site_key, site_url, item)
            seen.add(iid)
        report = _report_from_pool(site_key, site_url, items, meta, now, hot, cfg, week_id, start_dt, week_end, pool, max(len(seen), baseline_new))
        reports[report["week_id"]] = report
        ordered = [reports[k] for k in sorted(reports.keys(), reverse=True)][:26]
        reports = {r["week_id"]: r for r in ordered}
        if archive_path is not None:
            archive_path.parent.mkdir(parents=True, exist_ok=True)
            archive_state = {"schema": "weekly-archive-v2", "updated_at": _iso(now), "reports": reports, "state": {"week_id": week_id, "seen_ids": sorted(seen), "pool": list(pool.values())}}
            archive_path.write_text(json.dumps(archive_state, ensure_ascii=False, indent=1), encoding="utf-8")
        data_weekly = dist_dir / "data" / "weekly"
        data_weekly.mkdir(parents=True, exist_ok=True)
        for r in ordered:
            (data_weekly / f"{r['week_id']}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
        _write_json(dist_dir / "data" / "weekly.json", {"schema": "weekly-latest-v1", "week_id": report["week_id"], "report": report})
        _write_json(dist_dir / "data" / "weekly" / "index.json", {"schema": "weekly-index-v1", "updated_at": _iso(now), "weeks": [{"week_id": r["week_id"], "title": r["title"], "date_range": r["date_range"], "generated_at": r["generated_at"], "stats": r["stats"], "latest": r["week_id"] == ordered[0]["week_id"]} for r in ordered]})
        weekly_dir = dist_dir / "weekly"
        if weekly_dir.exists():
            shutil.rmtree(weekly_dir)
        weekly_dir.mkdir(parents=True, exist_ok=True)
        # Weekly lives inside the SPA under 每日简报 → 每周周报. Only a tiny redirect
        # remains at /weekly/ so old bookmarks land on the in-app archive route.
        (weekly_dir / "index.html").write_text(
            '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
            f'<meta http-equiv="refresh" content="0;url={_esc(site_url)}#/weekly"><link rel="canonical" href="{_esc(site_url)}#/weekly">'
            f'<title>每周周报</title></head><body><p>正在打开每周周报… <a href="{_esc(site_url)}#/weekly">继续</a></p></body></html>', encoding="utf-8")
        weekly_summary = {"enabled": True, "generated": True, "week_id": report["week_id"], "latest_url": site_url + "#/weekly", "stats": report["stats"], "archive_weeks": len(ordered)}
    # 3) RSS (clinical; AI4S already writes its richer feed), sitemap, robots.
    if write_feed:
        (dist_dir / "feed.xml").write_text(_rss(site_key, site_url, items, now), encoding="utf-8")
    (dist_dir / "sitemap.xml").write_text(_sitemap(items, ordered if cfg["enabled"] else [], site_url, now), encoding="utf-8")
    (dist_dir / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {site_url}sitemap.xml\n", encoding="utf-8")
    meta.setdefault("seo", {}).update({"item_pages": len(items), "weekly_pages": 0, "weekly_route": "#/weekly", "sitemap": "./sitemap.xml", "robots": "./robots.txt", "feed": "./feed.xml"})
    meta.setdefault("weekly", {}).update(weekly_summary)
    return {"items": len(items), "weekly": weekly_summary}
