"""Public pharma, drug-news, tech-blog and WeChat clinical-interpretation feeds.

All feeds are public RSS/Atom endpoints.  Each group isolates individual feed
failures; only a fully failed group is reported as an error.  Editorial texts
from WeChat/tech blogs are treated as commentary, never as primary evidence.
"""
from __future__ import annotations

import html as html_mod
import re
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from typing import Any

from .config import iso
from .sources import make_session

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
ACCEPT = "application/rss+xml, application/atom+xml, application/xml, text/xml, */*"

FINANCE_NOISE = r"\b(?:dividend|shareholders?|annual general meeting|agm|appoint\w*|board of directors|sustainab\w*|esg|corporate governance|award\w*|sponsor\w*ship|conference call|webcast|investor day|share repurchase|buyback|equity offering|quarterly results|full[- ]year results|financial results)\b"
DRUG_WORDS = r"clinical|trial|phase\s*(?:1|2|3|i{1,3}|iv)|efficacy|safety|endpoint|approv\w*|authori[sz]\w*|drug|medicine|therapy|treatment|vaccine|antibody|inhibitor|biologic|molecule|cancer|tumou?r|oncol\w*|diabetes|obesity|cardiovascular|immune|disease|patient|FDA|EMA|CHMP|MHRA|NMPA|marketing authori[sz]ation|药|临床|试验|治疗|疫苗|抗体|肿瘤|癌|患者|获批|疗效|适应症|新药|疾病"

PHARMA_FEEDS = [
    {"id": "astrazeneca", "name": "AstraZeneca · 新闻中心", "org": "AstraZeneca", "url": "https://www.astrazeneca.com/rss.xml", "homepage": "https://www.astrazeneca.com/media-centre.html", "label": "药企动态", "group": "pharma_company", "max_items": 10, "max_age": 150},
    {"id": "prn_health", "name": "PR Newswire · Health", "org": "PR Newswire Health", "url": "https://www.prnewswire.com/rss/health-latest-news/health-latest-news-list.rss", "homepage": "https://www.prnewswire.com/news-releases/health-latest-news/", "label": "新药资讯", "group": "press_release", "max_items": 10, "max_age": 90},
    {"id": "endpoints", "name": "Endpoints News", "org": "Endpoints News", "url": "https://endpts.com/feed/", "homepage": "https://endpts.com/", "label": "产业资讯", "group": "industry_media", "max_items": 8, "max_age": 90},
    {"id": "biopharmadive", "name": "BioPharma Dive", "org": "BioPharma Dive", "url": "https://www.biopharmadive.com/feeds/news/", "homepage": "https://www.biopharmadive.com/", "label": "产业资讯", "group": "industry_media", "max_items": 8, "max_age": 90},
    {"id": "gen", "name": "GEN · Genetic Engineering & Biotechnology News", "org": "GEN", "url": "https://www.genengnews.com/feed/", "homepage": "https://www.genengnews.com/", "label": "产业资讯", "group": "industry_media", "max_items": 8, "max_age": 90},
    {"id": "labiotech", "name": "Labiotech", "org": "Labiotech", "url": "https://www.labiotech.eu/feed/", "homepage": "https://www.labiotech.eu/", "label": "产业资讯", "group": "industry_media", "max_items": 8, "max_age": 90},
    {"id": "pharmatimes", "name": "PharmaTimes", "org": "PharmaTimes", "url": "https://www.pharmatimes.com/rss", "homepage": "https://www.pharmatimes.com/", "label": "产业资讯", "group": "industry_media", "max_items": 8, "max_age": 90},
    {"id": "pbr_pharma", "name": "Pharmaceutical Business Review", "org": "Pharmaceutical Business Review", "url": "https://www.pharmaceutical-business-review.com/feed/", "homepage": "https://www.pharmaceutical-business-review.com/", "label": "产业资讯", "group": "industry_media", "max_items": 8, "max_age": 90},
]

REGULATOR_FEEDS = [
    {"id": "mhra", "name": "MHRA · 英国药品和健康产品管理局", "org": "MHRA", "url": "https://www.gov.uk/search/news-and-communications.atom?organisations%5B%5D=medicines-and-healthcare-products-regulatory-agency", "homepage": "https://www.gov.uk/government/organisations/medicines-and-healthcare-products-regulatory-agency", "label": "监管审批", "max_items": 8, "max_age": 150},
    {"id": "cdc", "name": "CDC · Newsroom", "org": "CDC", "url": "https://tools.cdc.gov/api/v2/resources/media/132608.rss", "homepage": "https://www.cdc.gov/media/", "label": "监管审批", "max_items": 6, "max_age": 90},
]

TECH_FEEDS = [
    {"id": "deepmind", "name": "Google DeepMind · 研究博客", "org": "Google DeepMind", "url": "https://deepmind.google/blog/rss.xml", "homepage": "https://deepmind.google/discover/blog/", "max_items": 4, "max_age": 180},
    {"id": "msresearch", "name": "Microsoft Research · 研究博客", "org": "Microsoft Research", "url": "https://www.microsoft.com/en-us/research/feed/", "homepage": "https://www.microsoft.com/en-us/research/blog/", "max_items": 4, "max_age": 180},
    {"id": "googleresearch", "name": "Google Research · 研究博客", "org": "Google Research", "url": "https://research.google/blog/rss/", "homepage": "https://research.google/blog/", "max_items": 4, "max_age": 180},
    {"id": "huggingface", "name": "Hugging Face · 博客", "org": "Hugging Face", "url": "https://huggingface.co/blog/feed.xml", "homepage": "https://huggingface.co/blog", "max_items": 4, "max_age": 180},
    {"id": "nvidia", "name": "NVIDIA · 技术博客", "org": "NVIDIA", "url": "https://blogs.nvidia.com/feed/", "homepage": "https://blogs.nvidia.com/", "max_items": 4, "max_age": 150},
    {"id": "aws_ml", "name": "AWS Machine Learning · 博客", "org": "AWS", "url": "https://aws.amazon.com/blogs/machine-learning/feed/", "homepage": "https://aws.amazon.com/blogs/machine-learning/", "max_items": 4, "max_age": 180},
    {"id": "github_ai", "name": "GitHub Blog · AI & ML", "org": "GitHub", "url": "https://github.blog/ai-and-ml/feed/", "homepage": "https://github.blog/ai-and-ml/", "max_items": 4, "max_age": 180},
    {"id": "bair", "name": "Berkeley AI Research · 博客", "org": "BAIR", "url": "https://bair.berkeley.edu/blog/feed.xml", "homepage": "https://bair.berkeley.edu/blog/", "max_items": 4, "max_age": 180},
    {"id": "simon_willison", "name": "Simon Willison · 博客", "org": "Simon Willison", "url": "https://simonwillison.net/atom/everything/", "homepage": "https://simonwillison.net/", "max_items": 4, "max_age": 150},
    {"id": "latent_space", "name": "Latent Space", "org": "Latent Space", "url": "https://www.latent.space/feed", "homepage": "https://www.latent.space/", "max_items": 4, "max_age": 180},
    {"id": "mittr_biotech", "name": "MIT Technology Review · Biotechnology", "org": "MIT Technology Review", "url": "https://www.technologyreview.com/topic/biotechnology/feed", "homepage": "https://www.technologyreview.com/topic/biotechnology/", "max_items": 5, "max_age": 150},
    {"id": "mittr_ai", "name": "MIT Technology Review · AI", "org": "MIT Technology Review", "url": "https://www.technologyreview.com/topic/artificial-intelligence/feed", "homepage": "https://www.technologyreview.com/topic/artificial-intelligence/", "max_items": 4, "max_age": 150},
]

WECHAT_FEEDS = [
    {"id": "wx_shanghai_device", "account": "上海器审", "url": "https://wechat2rss.xlab.app/feed/7a292852e873eabf64cc2b76e0d883bae4306517.xml", "max_items": 4, "max_age": 120, "medical": True},
    {"id": "wx_aspirin", "account": "阿司匹林42195米", "url": "https://wechat2rss.xlab.app/feed/644f104d713e906e00ad1c5a0f91db5374cb5fb1.xml", "max_items": 4, "max_age": 150, "medical": True},
    {"id": "wx_cardio", "account": "胡大一谈医说病", "url": "https://wechat2rss.xlab.app/feed/711dd0c42a7a940c7438223ed2ee42131f6d555a.xml", "max_items": 4, "max_age": 150, "medical": True},
    {"id": "wx_jiqizhixin", "account": "机器之心", "url": "https://wechat2rss.xlab.app/feed/51e92aad2728acdd1fda7314be32b16639353001.xml", "max_items": 3, "max_age": 120},
    {"id": "wx_qbitai", "account": "量子位", "url": "https://wechat2rss.xlab.app/feed/7131b577c61365cb47e81000738c10d872685908.xml", "max_items": 3, "max_age": 120},
    {"id": "wx_aiera", "account": "新智元", "url": "https://wechat2rss.xlab.app/feed/ede30346413ea70dbef5d485ea5cbb95cca446e7.xml", "max_items": 3, "max_age": 120},
    {"id": "wx_paperweekly", "account": "PaperWeekly", "url": "https://wechat2rss.xlab.app/feed/3be891c2f4e526629ab055a297cc2cd6c1f0a563.xml", "max_items": 3, "max_age": 120},
    {"id": "wx_swarma", "account": "集智俱乐部", "url": "https://wechat2rss.xlab.app/feed/8540570d27c0bfe0a219173cf1ace83ae79445cb.xml", "max_items": 3, "max_age": 120},
    {"id": "wx_tencent_tech", "account": "腾讯技术工程", "url": "https://wechat2rss.xlab.app/feed/9685937b45fe9c7a526dbc32e4f24ba879a65b9a.xml", "max_items": 3, "max_age": 120},
    {"id": "wx_bytedance_tech", "account": "字节跳动技术团队", "url": "https://wechat2rss.xlab.app/feed/4025ea55575daf8bfd8227e68b28d9638b073267.xml", "max_items": 3, "max_age": 120},
    {"id": "wx_alibaba_tech", "account": "阿里技术", "url": "https://wechat2rss.xlab.app/feed/6e1f9b775f7a5841ac1a94310f0478b45a02ec01.xml", "max_items": 3, "max_age": 120},
    {"id": "wx_xiaomi_tech", "account": "小米技术", "url": "https://wechat2rss.xlab.app/feed/20bc9c3251b3c4f73d3b53aa1f1ab853d05d4cbc.xml", "max_items": 3, "max_age": 120},
    {"id": "wx_datawhale", "account": "Datawhale", "url": "https://wechat2rss.xlab.app/feed/4d620d988cb21cfeefd2263207221f0dc70df9ff.xml", "max_items": 3, "max_age": 120},
]

TECH_CLINICAL_RE = re.compile(
    r"clinical|clinicians?|patients?|trials?|healthcare|health care|medical|medicine|biomedical|drug|medicines?|therap\w*|diagnos\w*|disease|hospital|vaccines?|antibod\w*|cancer|tumou?r|oncology|diabetes|obesity|cardio\w*|neuro\w*|genom\w*|protein|EHR|electronic health record|radiology|pathology|mental health|FDA|approv\w*|临床|患者|医学|医疗|健康|药物|新药|疗法|疫苗|抗体|肿瘤|癌症|糖尿病|心血管|神经|病理|影像|指南|试验",
    re.I,
)
WECHAT_CLINICAL_RE = re.compile(
    r"临床试验|临床研究|临床指南|临床实践|新药|获批|适应证|适应症|疗效|安全性|主要终点|III期|II期|Ⅰ期|Ⅱ期|Ⅲ期|随机对照|双盲|疫苗|抗体|肿瘤|癌症|免疫治疗|靶向治疗|糖尿病|肥胖|心血管|卒中|阿尔茨海默|真实世界研究|药物审批|FDA|EMA|NMPA|approv\w*|phase\s*(?:1|2|3|i{1,3})|clinical trial|randomi[sz]ed|endpoint|efficacy|safety|antibody|vaccine|oncol\w*|cancer|tribe|GLP-1|ADC|CAR-T|PD-1|PD-L1",
    re.I,
)

TECH_TITLE_RE = re.compile(
    r"\b(?:clinical|clinicians?|patients?|doctors?|physicians?|hospitals?|healthcare|health care|medical|medicine|biomed\w*|drugs?|medicines?|therap\w*|treatment|diagnos\w*|disease|cancer|tumou?r|oncol\w*|diabet\w*|obesity|cardio\w*|alzheimer|parkinson|vaccines?|antibod\w*|genom\w*|protein|kinome|alphafold|drug discovery|radiology|pathology|mental health|electronic health|surgery)\b|(?<![A-Za-z])(?:FDA|EMA|MHRA|EHR|IVF)\b|临床|医学|医疗|健康|疾病|医生|患者|药物|新药|疗法|疫苗|抗体|肿瘤|癌症|糖尿病|心血管|病理|影像|手术|医院",
    re.I,
)
WECHAT_MED_TITLE_RE = re.compile(
    r"临床|试验|随机|双盲|新药|药物|获批|审批|适应症|适应证|疗效|安全性|主要终点|患者|疾病|肿瘤|癌|心血管|心脏|卒中|糖尿病|免疫|疫苗|抗体|治疗|诊断|指南|共识|手术|介入|队列|真实世界|FDA|EMA|NMPA|医疗|器械|器审|医工|临床研究|clinical|trial|drug|approv\w*|therapy|treatment|vaccine|antibody|cancer|tumou?r|oncol\w*|diabet\w*|cardio\w*|neuro\w*|patient|disease|surgery|diagnos\w*|guideline|medical|device",
    re.I,
)
REGULATOR_INCLUDE = re.compile(r"approv\w*|authori[sz]\w*|marketing authori[sz]ation|clinical trial|medicine|drug|vaccine|therap\w*|treatment|cancer|safety|recall|withdraw|licen[sc]e|new active substance|new indication", re.I)
REGULATOR_EXCLUDE = re.compile(r"business plan|corporate plan|annual report|strategy|consultation|seeks views|governance|parliament|regulations|framework|appointments?|pay\b|workforce|freedom of information|equality|data strategy|digital strategy", re.I)
COMMENTARY_EXCLUDE = FINANCE_NOISE + r"|签约|揭牌|仪式|受聘|特聘|要闻|首次会议|会议召开|案例分享|入选|讲话|发言|论坛|峰会|年会|培训班|招聘|招生|公示|名单|招标|采购|获批上市企业|喜报|获奖|表彰|祝贺|顺利召开|圆满举行|隆重举行|周年庆|纪念活动|义诊|健康讲座|直播预告"


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def _clean(value: Any, limit: int = 2200) -> str:
    text = html_mod.unescape(re.sub(r"<[^>]+>", " ", str(value or "")))
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit]


def _date(value: str) -> datetime | None:
    value = (value or "").strip()
    if not value:
        return None
    try:
        dt = parsedate_to_datetime(value)
    except (TypeError, ValueError):
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _fetch_one(feed: dict[str, Any], now: datetime) -> tuple[list[dict[str, Any]], str]:
    session = make_session()
    session.headers.update({"User-Agent": UA, "Accept": ACCEPT})
    rows: list[dict[str, Any]] = []
    try:
        r = session.get(feed["url"], timeout=(8, 24))
        r.raise_for_status()
        root = ET.fromstring(r.content)
        include = re.compile(feed.get("include", ""), re.I) if feed.get("include") else None
        include_title = re.compile(feed.get("include_title", ""), re.I) if feed.get("include_title") else None
        exclude = re.compile(feed.get("exclude", ""), re.I) if feed.get("exclude") else None
        max_age = int(feed.get("max_age", 120))
        for el in root.iter():
            if _local(el.tag) not in ("item", "entry"):
                continue
            fields: dict[str, list[str]] = {}
            link = ""
            for child in list(el):
                name = _local(child.tag)
                if name == "link":
                    href = child.attrib.get("href", "")
                    rel = child.attrib.get("rel", "alternate")
                    if href and rel in ("alternate", ""):
                        link = link or href
                    text = "".join(child.itertext()).strip()
                    if text and not link:
                        link = text
                elif name not in ("link",):
                    value = "".join(child.itertext()).strip()
                    if value:
                        fields.setdefault(name, []).append(value)
            title = _clean((fields.get("title") or [""])[0], 420)
            link = link.strip() or (fields.get("guid") or [""])[0]
            if not title or not link.startswith(("http://", "https://")):
                continue
            raw = next((v for k, vals in fields.items() if k in ("encoded", "content") for v in vals), "")
            if not raw:
                raw = (fields.get("description") or fields.get("summary") or [""])[0]
            desc = _clean(raw, 2400) or title
            dt = _date(next((v[0] for k, v in fields.items() if k in ("pubdate", "published", "updated", "date") and v), ""))
            if not dt:
                continue
            if dt > now + timedelta(days=3) or now - dt > timedelta(days=max_age):
                continue
            text = f"{title}\n{desc}"
            if exclude and exclude.search(title):
                continue
            if include_title and not include_title.search(title):
                continue
            if include and not include.search(text):
                continue
            item_type = feed["item_type"]
            row = {
                "source": feed["group_id"], "source_name": feed["name"], "source_kind": "industry_news" if item_type == "drug_news" else "commentary",
                "external_id": f"news:{link}", "item_type": item_type, "title": title, "abstract": desc, "summary_en": desc,
                "authors": [], "venue": feed.get("venue") or feed["name"], "organization": feed["org"],
                "published_at": dt.strftime("%Y-%m-%dT%H:%M:%SZ"), "updated_at": dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "url": link, "nct_id": None, "doi": None, "pmid": None, "conditions": [], "interventions": [],
                "trial_results": None, "guideline": None,
                "meta": {"feed_id": feed["id"], "feed_url": feed["url"], "homepage": feed.get("homepage", ""), "channel_label": feed.get("label") or feed.get("group") or ""},
            }
            if feed.get("group") == "research":
                row["doi"] = next((v for v in fields.get("doi", []) + fields.get("identifier", [])
                                   if re.match(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)?10\.\d{4,9}/", v, re.I)), None)
            # Only use feed-declared media/enclosure/thumbnail URLs; never scrape article pages.
            image_url = ""
            for node in el.iter():
                if _local(node.tag) not in ("content", "thumbnail", "enclosure"):
                    continue
                cand = str(node.attrib.get("url") or node.attrib.get("href") or "").strip()
                mime = str(node.attrib.get("type") or "").lower()
                medium = str(node.attrib.get("medium") or "").lower()
                if cand.startswith("https://") and ("image" in mime or medium == "image" or cand.lower().split("?")[0].endswith((".jpg", ".jpeg", ".png", ".webp", ".gif"))):
                    image_url = cand
                    break
            if image_url:
                row["image_url"] = image_url
                row["image_credit"] = feed.get("name") or feed.get("org") or "来源媒体"
                row["image_source"] = "rss-feed-media"
            if item_type == "commentary":
                row["commentary_group"] = feed.get("commentary_group", "tech_blog")
                row["commentary_label"] = feed.get("commentary_label", "技术博客")
            else:
                row["news_group"] = feed.get("news_group", feed.get("group", ""))
                row["news_label"] = feed.get("label", "新药资讯")
            rows.append(row)
        rows.sort(key=lambda x: x["published_at"], reverse=True)
        return rows[: int(feed.get("max_items", 8))], ""
    except Exception as exc:
        status = getattr(getattr(exc, "response", None), "status_code", "")
        return [], f"{feed['id']}: {type(exc).__name__} {status}".strip()
    finally:
        session.close()


def _collect_group(feeds: list[dict[str, Any]], now: datetime, group_id: str, total_limit: int) -> list[dict[str, Any]]:
    all_rows: list[dict[str, Any]] = []
    errors: list[str] = []
    with ThreadPoolExecutor(max_workers=5) as pool:
        futures = [pool.submit(_fetch_one, {**feed, "group_id": group_id}, now) for feed in feeds]
        for fut in futures:
            rows, err = fut.result()
            all_rows.extend(rows)
            if err:
                errors.append(err)
    if len(errors) == len(feeds):
        raise RuntimeError("all feeds failed: " + "; ".join(errors)[:300])
    # one URL is one story; keep the freshest/richest copy
    dedup: dict[str, dict[str, Any]] = {}
    for row in all_rows:
        key = row["external_id"]
        if key not in dedup or len(row["abstract"]) > len(dedup[key]["abstract"]):
            dedup[key] = row
    rows = sorted(dedup.values(), key=lambda x: x["published_at"], reverse=True)
    # Some PR feeds publish the same release under more than one URL.
    unique: list[dict[str, Any]] = []
    seen_titles: set[str] = set()
    for row in rows:
        title_key = re.sub(r"[^0-9a-z\u4e00-\u9fff]+", " ", (row.get("title") or "").lower()).strip()
        if title_key in seen_titles:
            continue
        seen_titles.add(title_key)
        unique.append(row)
    # Round-robin across feeds, then sort by date: a high-volume wire feed
    # must not crowd official companies, smaller regulators or boutique blogs
    # out of the snapshot.
    buckets: dict[str, list[dict[str, Any]]] = {}
    for row in unique:
        fid = str((row.get("meta") or {}).get("feed_id") or row.get("source_name") or "")
        buckets.setdefault(fid, []).append(row)
    for bucket in buckets.values():
        bucket.sort(key=lambda x: x["published_at"], reverse=True)
    selected: list[dict[str, Any]] = []
    while len(selected) < total_limit:
        progressed = False
        for feed in feeds:
            bucket = buckets.get(feed["id"]) or []
            if bucket and len(selected) < total_limit:
                selected.append(bucket.pop(0))
                progressed = True
        if not progressed:
            break
    selected.sort(key=lambda x: x["published_at"], reverse=True)
    return selected


def collect_pharma_news(session, now: datetime) -> list[dict[str, Any]]:
    feeds = [{**f, "item_type": "drug_news", "include": DRUG_WORDS, "exclude": FINANCE_NOISE} for f in PHARMA_FEEDS]
    return _collect_group(feeds, now, "pharma_news", 24)


def collect_drug_regulators(session, now: datetime) -> list[dict[str, Any]]:
    feeds = [{**f, "item_type": "drug_news", "news_group": "regulator", "include_title": REGULATOR_INCLUDE.pattern, "exclude": REGULATOR_EXCLUDE.pattern} for f in REGULATOR_FEEDS]
    return _collect_group(feeds, now, "drug_regulators", 12)


def collect_tech_blogs(session, now: datetime) -> list[dict[str, Any]]:
    feeds = [{**f, "item_type": "commentary", "commentary_group": "tech_blog", "commentary_label": "技术博客", "include_title": TECH_TITLE_RE.pattern, "exclude": COMMENTARY_EXCLUDE,
              "venue": "技术与研究博客"} for f in TECH_FEEDS]
    return _collect_group(feeds, now, "tech_blogs", 14)


def collect_wechat_trials(session, now: datetime) -> list[dict[str, Any]]:
    feeds = []
    for f in WECHAT_FEEDS:
        feeds.append({
            **f, "item_type": "commentary", "commentary_group": "wechat", "commentary_label": "微信解读",
            "group_id": "wechat_clinical", "name": f"微信公众号 · {f['account']}", "org": f["account"], "venue": "微信公众号",
            "homepage": "https://wechat2rss.xlab.app/list/all/", "news_group": "wechat", "news_label": "微信解读",
            "include_title": (WECHAT_MED_TITLE_RE if f.get("medical") else TECH_TITLE_RE).pattern, "exclude": COMMENTARY_EXCLUDE,
        })
    return _collect_group(feeds, now, "wechat_clinical", 14)
