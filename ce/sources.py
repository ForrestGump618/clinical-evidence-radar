from __future__ import annotations

import re
import html as html_mod
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .conferences import conference_for

CT_BASE = "https://clinicaltrials.gov/api/v2/studies"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
UA = "Mozilla/5.0 (compatible; ClinicalEvidenceRadar/1.0; https://forrestgump618.github.io/clinical-evidence-radar/)"


def make_session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept": "application/json, application/xml, text/xml, */*"})
    retry = Retry(total=2, connect=2, read=2, status=2, backoff_factor=0.8,
                  status_forcelist=(429, 500, 502, 503, 504), allowed_methods=frozenset(["GET", "POST"]))
    s.mount("https://", HTTPAdapter(max_retries=retry, pool_connections=4, pool_maxsize=4))
    return s


def _date(struct: Any) -> str:
    if not isinstance(struct, dict):
        return ""
    value = str(struct.get("date") or struct.get("startDate") or "").strip()
    if re.fullmatch(r"\d{4}-\d{2}", value):
        value += "-01"
    return value if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value) else ""


def _iso_day(value: str) -> str:
    return f"{value}T00:00:00Z" if value else ""


def _clean(text: Any, limit: int = 1600) -> str:
    return " ".join(str(text or "").replace("\u00a0", " ").split())[:limit]


def _parse_primary_outcomes(results: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    measures = ((results.get("outcomeMeasuresModule") or {}).get("outcomeMeasures") or [])
    primaries = [m for m in measures if str(m.get("type") or "").upper() == "PRIMARY"]
    for om in primaries[:3]:
        groups = {g.get("id"): _clean(g.get("title"), 120) for g in om.get("groups") or [] if g.get("id")}
        measurements: list[dict[str, Any]] = []
        for cl in om.get("classes") or []:
            for cat in cl.get("categories") or []:
                for m in cat.get("measurements") or []:
                    if m.get("groupId"):
                        measurements.append({
                            "group_id": m.get("groupId"), "group": groups.get(m.get("groupId"), m.get("groupId")),
                            "value": _clean(m.get("value"), 80), "lower": _clean(m.get("lowerLimit"), 40),
                            "upper": _clean(m.get("upperLimit"), 40),
                        })
        analyses = []
        for a in (om.get("analyses") or [])[:2]:
            analyses.append({
                "param_type": _clean(a.get("paramType"), 80), "param_value": _clean(a.get("paramValue"), 80),
                "p_value": _clean(a.get("pValue"), 60), "ci_lower": _clean(a.get("ciLowerLimit"), 50),
                "ci_upper": _clean(a.get("ciUpperLimit"), 50), "ci_pct": _clean(a.get("ciPctValue"), 20),
                "non_inferiority": _clean(a.get("nonInferiorityType"), 50),
            })
        rows.append({
            "title": _clean(om.get("title"), 260), "description": _clean(om.get("description"), 600),
            "param_type": _clean(om.get("paramType"), 80), "dispersion": _clean(om.get("dispersionType"), 100),
            "unit": _clean(om.get("unitOfMeasure"), 80), "time_frame": _clean(om.get("timeFrame"), 260),
            "groups": [{"id": k, "title": v} for k, v in groups.items()],
            "measurements": measurements[:12], "analyses": analyses,
        })
    return rows


def _parse_trial(raw: dict[str, Any], source_id: str, source_name: str, ongoing: bool) -> dict[str, Any] | None:
    proto = raw.get("protocolSection") or {}
    ident = proto.get("identificationModule") or {}
    nct = str(ident.get("nctId") or "").strip()
    title = _clean(ident.get("briefTitle") or ident.get("officialTitle"), 400)
    if not nct or not title:
        return None
    status = proto.get("statusModule") or {}
    design = proto.get("designModule") or {}
    sponsor = ((proto.get("sponsorCollaboratorsModule") or {}).get("leadSponsor") or {}).get("name") or ""
    conditions = [str(x).strip() for x in ((proto.get("conditionsModule") or {}).get("conditions") or []) if str(x).strip()]
    interventions = [str((x or {}).get("name") or "").strip() for x in ((proto.get("armsInterventionsModule") or {}).get("interventions") or []) if str((x or {}).get("name") or "").strip()]
    try:
        enrollment = int((design.get("enrollmentInfo") or {}).get("count") or 0)
    except (TypeError, ValueError):
        enrollment = 0
    phases = []
    for x in design.get("phases") or []:
        phases.append({"PHASE1": "I", "PHASE2": "II", "PHASE3": "III", "PHASE4": "IV", "EARLY_PHASE1": "早期 I"}.get(str(x), str(x)))
    phase_label = "/".join(dict.fromkeys(phases)) or "未标注"
    results = raw.get("resultsSection") or {}
    has_results = bool(raw.get("hasResults") or results)
    primary_outcomes = _parse_primary_outcomes(results) if has_results else []
    more_info = results.get("moreInfoModule") or {}
    lim = more_info.get("limitationsAndCaveats") if isinstance(more_info.get("limitationsAndCaveats"), dict) else {}
    limitations = _clean(lim.get("description"), 1000) if isinstance(lim, dict) else ""
    results_date = _date(status.get("resultsFirstPostDateStruct"))
    update_date = _date(status.get("lastUpdatePostDateStruct"))
    completion_date = _date(status.get("primaryCompletionDateStruct")) or _date(status.get("completionDateStruct"))
    start_date = _date(status.get("startDateStruct"))
    published = results_date or update_date or completion_date or start_date
    if not published:
        return None
    brief_summary = _clean((proto.get("descriptionModule") or {}).get("briefSummary"), 1600)
    detailed = _clean((proto.get("descriptionModule") or {}).get("detailedDescription"), 1200)
    outcome_line = ""
    if primary_outcomes:
        p0 = primary_outcomes[0]
        vals = "；".join(f"{m.get('group')}: {m.get('value')} {p0.get('unit','')}" + (f" ({m.get('lower')}–{m.get('upper')})" if m.get("lower") and m.get("upper") else "") for m in p0.get("measurements", [])[:4])
        a = (p0.get("analyses") or [{}])[0]
        stat = f" | {a.get('param_type','')} {a.get('param_value','')} p={a.get('p_value','')}".strip() if (a.get("p_value") or a.get("param_value")) else ""
        outcome_line = f"{p0.get('title')}: {vals}{stat}".strip()
    status_text = str(status.get("overallStatus") or "").replace("_", " ").title()
    return {
        "source": source_id, "source_name": source_name, "source_kind": "trial_registry",
        "external_id": f"nct:{nct}", "item_type": "trial", "title": title,
        "abstract": brief_summary or detailed, "summary_en": brief_summary,
        "authors": [sponsor] if sponsor else [], "venue": "ClinicalTrials.gov",
        "organization": sponsor or "ClinicalTrials.gov 登记方", "published_at": _iso_day(published),
        "updated_at": _iso_day(update_date or published), "url": f"https://clinicaltrials.gov/study/{nct}",
        "nct_id": nct, "doi": None, "pmid": None, "conditions": conditions[:8], "interventions": interventions[:8],
        "status": status_text, "phase_label": phase_label, "enrollment": enrollment,
        "trial_results": {"has_results": has_results, "results_first_post_date": _iso_day(results_date),
                          "primary_outcomes": primary_outcomes, "limitations": limitations, "outcome_line": outcome_line, "ongoing": bool(ongoing)},
        "guideline": None,
        "meta": {"nct_id": nct, "conditions": conditions, "interventions": interventions, "phase": phase_label,
                 "status": status.get("overallStatus"), "enrollment": enrollment, "has_results": has_results},
    }


def collect_trial_results(session: requests.Session, now: datetime) -> list[dict[str, Any]]:
    params = {"filter.advanced": "AREA[Phase](PHASE2 OR PHASE3) AND AREA[HasResults]true",
              "sort": "ResultsFirstPostDate:desc", "pageSize": 24}
    resp = session.get(CT_BASE, params=params, timeout=(10, 70))
    resp.raise_for_status()
    out: list[dict[str, Any]] = []
    for raw in resp.json().get("studies") or []:
        if not raw.get("hasResults"):
            continue
        item = _parse_trial(raw, "ctgov_results", "ClinicalTrials.gov · 近期结果", ongoing=False)
        if item:
            out.append(item)
        if len(out) >= 18:
            break
    return out


def collect_trial_ongoing(session: requests.Session, now: datetime) -> list[dict[str, Any]]:
    fields = "NCTId,BriefTitle,OverallStatus,Phase,StudyType,LeadSponsorName,Condition,InterventionName,EnrollmentCount,StartDate,PrimaryCompletionDate,CompletionDate,LastUpdatePostDate,ResultsFirstPostDate,HasResults,BriefSummary,DetailedDescription"
    params = {"filter.advanced": "AREA[Phase]PHASE3 AND AREA[OverallStatus](RECRUITING OR ACTIVE_NOT_RECRUITING)",
              "sort": "LastUpdatePostDate:desc", "pageSize": 60, "fields": fields}
    resp = session.get(CT_BASE, params=params, timeout=(10, 60))
    resp.raise_for_status()
    out: list[dict[str, Any]] = []
    for raw in resp.json().get("studies") or []:
        design = ((raw.get("protocolSection") or {}).get("designModule") or {})
        if str(design.get("studyType") or "") != "INTERVENTIONAL":
            continue
        item = _parse_trial(raw, "ctgov_ongoing", "ClinicalTrials.gov · 关键在研试验", ongoing=True)
        if item and item.get("enrollment", 0) >= 80:
            out.append(item)
    out.sort(key=lambda x: (x.get("enrollment") or 0, x.get("updated_at") or ""), reverse=True)
    return out[:10]


ORG_PATTERNS = [
    ("WHO", r"World Health Organization|世界卫生组织", r"\bWHO\b(?!\s*(?:grade|grading|classification))"),
    ("NICE", r"National Institute for Health and Care Excellence", r"\bNICE\b(?=\s+(?:guideline|guidance|recommend|technology|assessment))"),
    ("USPSTF", r"U\.S\. Preventive Services Task Force", r"\bUSPSTF\b"),
    ("CDC", r"Centers for Disease Control and Prevention", r"\bCDC\b"),
    ("ESMO", r"European Society for Medical Oncology", r"\bESMO\b"),
    ("ASCO", r"American Society of Clinical Oncology", r"\bASCO\b"),
    ("ACC/AHA", r"American College of Cardiology|American Heart Association", r"\bAHA/ACC\b|\bACC/AHA\b"),
    ("ESC", r"European Society of Cardiology", r"\bESC\b"),
    ("KDIGO", r"Kidney Disease[^.]{0,30}Improving Global Outcomes", r"\bKDIGO\b"),
    ("IDSA", r"Infectious Diseases Society of America", r"\bIDSA\b"),
    ("ADA", r"American Diabetes Association", r"\bADA\b"),
    ("EULAR", r"European Alliance of Associations for Rheumatology", r"\bEULAR\b"),
    ("ACR", r"American College of Rheumatology", r"\bACR\b"),
    ("AAN", r"American Academy of Neurology", r"\bAAN\b"),
    ("ACOG", r"American College of Obstetricians and Gynecologists", r"\bACOG\b"),
    ("AAP", r"American Academy of Pediatrics", r"\bAAP\b"),
    ("ESAIC", r"European Society of Anaesthesiology", r"\bESAIC\b"),
    ("NCCN", r"National Comprehensive Cancer Network", r"\bNCCN\b"),
    ("ERS/ATS", r"European Respiratory Society|American Thoracic Society", r""),
    ("EASL/AASLD", r"European Association for the Study of the Liver|American Association for the Study of Liver Diseases", r""),
    ("SGO/ESGO", r"Society of Gynecologic Oncology|European Society of Gynaecological Oncology", r""),
]


def _org(text: str) -> str:
    # Acronyms are matched case-sensitively to avoid ordinary words ("nice")
    # and abbreviations ("WHO grade" in neuropathology) being misread as bodies.
    for name, full, acronym in ORG_PATTERNS:
        if full and re.search(full, text, re.I):
            return name
        if acronym and re.search(acronym, text):
            return name
    return "同行评议期刊 / 学会"


def _pubmed_date(article: ET.Element) -> str:
    candidates: list[tuple[str, str, str]] = []
    for ad in article.findall(".//ArticleDate"):
        candidates.append((ad.findtext("Year") or "", ad.findtext("Month") or "1", ad.findtext("Day") or "1"))
    for pd in article.findall(".//Journal/JournalIssue/PubDate"):
        if pd.findtext("Year"):
            candidates.append((pd.findtext("Year") or "", pd.findtext("Month") or "1", pd.findtext("Day") or "1"))
    months = {m: i + 1 for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}
    for year, month, day in candidates:
        try:
            m = int(month) if str(month).isdigit() else months.get(str(month)[:3].title(), 1)
            return datetime(int(year), m, int(day)).date().isoformat()
        except (TypeError, ValueError):
            continue
    return ""


def _fetch_pubmed(term: str, *, retmax: int) -> list[dict[str, Any]]:
    s = make_session()
    try:
        r = s.get(EUTILS + "esearch.fcgi", params={"db": "pubmed", "term": term, "retmax": retmax, "sort": "pub_date", "retmode": "json"}, timeout=(8, 30))
        r.raise_for_status()
        ids = (r.json().get("esearchresult") or {}).get("idlist") or []
        if not ids:
            return []
        r2 = s.post(EUTILS + "efetch.fcgi", data={"db": "pubmed", "id": ",".join(ids[:retmax]), "rettype": "abstract", "retmode": "xml"}, timeout=(8, 55))
        r2.raise_for_status()
        root = ET.fromstring(r2.content)
    finally:
        s.close()
    out: list[dict[str, Any]] = []
    for art in root.findall(".//PubmedArticle"):
        pmid = art.findtext(".//PMID") or ""
        title = _clean("".join(art.find(".//ArticleTitle").itertext()).strip(), 400) if art.find(".//ArticleTitle") is not None else ""
        journal = _clean(art.findtext(".//Journal/Title") or art.findtext(".//MedlineJournalInfo/MedlineTA") or "", 240)
        pubtypes = [_clean(x.text, 80) for x in art.findall(".//PublicationType") if x.text]
        if not pmid or not title:
            continue
        if not any(("guideline" in p.lower() or "consensus" in p.lower()) for p in pubtypes):
            continue
        parts = []
        for node in art.findall(".//Abstract/AbstractText"):
            label = node.attrib.get("Label")
            text = "".join(node.itertext()).strip()
            if text:
                parts.append((label + ": " if label else "") + text)
        abstract = _clean(" ".join(parts), 1800)
        if not abstract:
            continue
        doi = ""
        for aid in art.findall("./PubmedData/ArticleIdList/ArticleId"):
            if aid.attrib.get("IdType") == "doi" and aid.text:
                doi = aid.text.strip().lower()
                break
        pub_date = _pubmed_date(art)
        if not pub_date:
            continue
        full = f"{title}\n{abstract}\n{journal}"
        org = _org(full)
        is_practice = any(p.lower() == "guideline" or "practice guideline" in p.lower() for p in pubtypes)
        gtype = "临床实践指南" if is_practice else "专家共识"
        out.append({
            "source": "", "source_name": "", "source_kind": "guideline_index", "external_id": f"pmid:{pmid}",
            "item_type": "guideline", "title": title, "abstract": abstract, "summary_en": abstract,
            "authors": [], "venue": journal, "organization": org, "published_at": _iso_day(pub_date),
            "updated_at": _iso_day(pub_date), "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
            "nct_id": None, "doi": doi or None, "pmid": pmid, "conditions": [], "interventions": [],
            "status": "", "phase_label": "", "enrollment": 0, "trial_results": None,
            "guideline": {"journal": journal, "guideline_type": gtype, "publication_types": pubtypes},
            "meta": {"pmid": pmid, "doi": doi or None, "journal": journal, "organization": org, "guideline_type": gtype},
        })
    return out


def collect_guidelines_broad(session: requests.Session, now: datetime) -> list[dict[str, Any]]:
    start = (now.date() - timedelta(days=120)).strftime("%Y/%m/%d")
    end = now.date().strftime("%Y/%m/%d")
    term = f'(guideline[pt] OR practice guideline[pt] OR consensus development conference[pt]) AND ("{start}"[dp] : "{end}"[dp])'
    rows = _fetch_pubmed(term, retmax=36)
    for r in rows:
        r["source"], r["source_name"] = "pubmed_guidelines", "PubMed · 最新临床指南"
    return rows[:18]


def collect_guidelines_authoritative(session: requests.Session, now: datetime) -> list[dict[str, Any]]:
    start = (now.date() - timedelta(days=150)).strftime("%Y/%m/%d")
    end = now.date().strftime("%Y/%m/%d")
    orgs = '(WHO[tiab] OR "World Health Organization"[tiab] OR NICE[tiab] OR "National Institute for Health and Care Excellence"[tiab] OR USPSTF[tiab] OR "Preventive Services Task Force"[tiab] OR CDC[tiab] OR ASCO[tiab] OR ESMO[tiab] OR ACC[tiab] OR AHA[tiab] OR ESC[tiab] OR KDIGO[tiab] OR NCCN[tiab] OR IDSA[tiab] OR "American Diabetes Association"[tiab] OR EULAR[tiab] OR "American College of Rheumatology"[tiab] OR "American Academy of Neurology"[tiab] OR ACOG[tiab] OR "American Academy of Pediatrics"[tiab] OR ESAIC[tiab] OR "European Respiratory Society"[tiab] OR "American Thoracic Society"[tiab])'
    term = f'(guideline[pt] OR practice guideline[pt] OR consensus development conference[pt] OR consensus statement[pt]) AND {orgs} AND ("{start}"[dp] : "{end}"[dp])'
    rows = _fetch_pubmed(term, retmax=36)
    for r in rows:
        r["source"], r["source_name"] = "pubmed_authoritative_guidelines", "PubMed · 权威机构指南"
    return rows[:18]


def collect_ctis_trials(session: requests.Session, now: datetime) -> list[dict[str, Any]]:
    """EU Clinical Trials Information System — public read-only search API."""
    body = {"pagination": {"page": 1, "size": 60}, "searchCriteria": {"containAll": "phase III"}}
    r = session.post("https://euclinicaltrials.eu/ctis-public-api/search", json=body, timeout=(10, 35))
    r.raise_for_status()
    rows = []
    for rec in (r.json().get("data") or []):
        title = _clean(rec.get("ctTitle") or rec.get("shortTitle"), 400)
        ct = _clean(rec.get("ctNumber"), 50)
        if not title or not ct:
            continue
        phase_raw = str(rec.get("trialPhase") or "")
        if "III" not in phase_raw:
            continue
        try:
            updated = datetime.strptime(str(rec.get("lastUpdated") or ""), "%d/%m/%Y").replace(tzinfo=timezone.utc)
        except ValueError:
            continue
        if now - updated > timedelta(days=300) or updated > now + timedelta(days=3):
            continue
        status_code = int(rec.get("ctStatus") or 0)
        status = "已获授权" if status_code in (2, 3, 4, 5) else "评估中" if status_code == 1 else f"状态 {status_code}"
        conditions = [x.strip() for x in str(rec.get("conditions") or "").split(",") if x.strip()]
        countries = [str(x).split(":")[0].strip() for x in (rec.get("trialCountries") or []) if str(x).strip()]
        try:
            enrollment = int(str(rec.get("totalNumberEnrolled") or "0").replace(",", ""))
        except ValueError:
            enrollment = 0
        product = _clean(rec.get("product"), 180)
        abstract = _clean(" ".join(x for x in [
            f"Sponsor: {rec.get('sponsor') or ''}", f"Product: {product}" if product else "",
            f"Conditions: {rec.get('conditions') or ''}", f"Trial phase: {phase_raw}",
            f"Endpoint: {rec.get('endPoint') or ''}", f"Primary endpoint: {rec.get('primaryEndPoint') or ''}",
            f"Countries: {', '.join(countries)}" if countries else "",
        ] if x), 1800)
        rows.append({
            "source": "ctis_trials", "source_name": "EU CTIS · 欧盟临床试验信息系统", "source_kind": "trial_registry",
            "external_id": f"ctis:{ct}", "item_type": "trial", "title": title, "abstract": abstract, "summary_en": abstract,
            "authors": [], "venue": "EU CTIS", "organization": _clean(rec.get("sponsor") or "EU CTIS 申办方", 200),
            "published_at": f"{updated.strftime('%Y-%m-%d')}T00:00:00Z", "updated_at": f"{updated.strftime('%Y-%m-%d')}T00:00:00Z",
            "url": f"https://euclinicaltrials.eu/search-for-clinical-trials/?lang=en&ctNumber={ct}", "nct_id": None, "doi": None, "pmid": None,
            "conditions": conditions[:6], "interventions": [product] if product else [], "status": status, "phase_label": "III",
            "enrollment": enrollment, "trial_results": {"has_results": False, "ongoing": True, "primary_outcomes": [], "limitations": "", "outcome_line": ""},
            "guideline": None, "meta": {"ct_number": ct, "countries": countries, "phase": phase_raw, "status": status},
        })
    rows.sort(key=lambda x: x["updated_at"], reverse=True)
    return rows[:10]


def collect_ctgov_china(session: requests.Session, now: datetime) -> list[dict[str, Any]]:
    fields = "NCTId,BriefTitle,OverallStatus,Phase,StudyType,LeadSponsorName,Condition,InterventionName,EnrollmentCount,StartDate,PrimaryCompletionDate,CompletionDate,LastUpdatePostDate,ResultsFirstPostDate,HasResults,BriefSummary,DetailedDescription,LocationCountry"
    params = {"filter.advanced": "AREA[Phase]PHASE3 AND AREA[LocationCountry]China AND AREA[OverallStatus](RECRUITING OR ACTIVE_NOT_RECRUITING OR COMPLETED)",
              "sort": "LastUpdatePostDate:desc", "pageSize": 60, "fields": fields}
    r = session.get(CT_BASE, params=params, timeout=(10, 55))
    r.raise_for_status()
    out = []
    for raw in r.json().get("studies") or []:
        design = ((raw.get("protocolSection") or {}).get("designModule") or {})
        if str(design.get("studyType") or "") != "INTERVENTIONAL":
            continue
        item = _parse_trial(raw, "ctgov_china", "ClinicalTrials.gov · 中国地区关键试验", ongoing=True)
        if item and (item.get("enrollment") or 0) >= 100:
            item["meta"]["country"] = "China"
            item["meta"]["region"] = "中国"
            item["trial_results"]["ongoing"] = not bool(item["trial_results"].get("has_results"))
            out.append(item)
    out.sort(key=lambda x: (x.get("updated_at") or "", x.get("enrollment") or 0), reverse=True)
    return out[:10]


def collect_china_guidelines(session: requests.Session, now: datetime) -> list[dict[str, Any]]:
    start = (now.date() - timedelta(days=180)).strftime("%Y/%m/%d")
    end = now.date().strftime("%Y/%m/%d")
    term = f'(guideline[pt] OR practice guideline[pt] OR consensus development conference[pt] OR consensus statement[pt]) AND (China[tiab] OR Chinese[tiab] OR "Chinese Medical Association"[tiab] OR "National Health Commission"[tiab]) AND ("{start}"[dp] : "{end}"[dp])'
    rows = _fetch_pubmed(term, retmax=30)
    for r in rows:
        r["source"], r["source_name"] = "pubmed_china_guidelines", "PubMed · 中国指南与共识"
    return rows[:10]


def collect_asco_post_conferences(session: requests.Session, now: datetime) -> list[dict[str, Any]]:
    """Conference results reported by The ASCO Post, including ASH/SABCS/ASCO/ESMO."""
    r = session.get("https://ascopost.com/rss/", timeout=(10, 35), headers={"Accept": "application/rss+xml, application/xml, text/xml, */*"})
    r.raise_for_status()
    root = ET.fromstring(r.content)
    out = []
    for item in root.findall(".//item"):
        title = html_mod.unescape(_clean(item.findtext("title"), 420))
        link = _clean(item.findtext("link"), 500)
        if not title or not link:
            continue
        conf = conference_for(title)
        if not conf:
            continue
        desc = _clean(html_mod.unescape(re.sub(r"<[^>]+>", " ", item.findtext("description") or item.findtext("{http://purl.org/rss/1.0/modules/content/}encoded") or "")), 1800)
        date_raw = _clean(item.findtext("pubDate"), 80)
        try:
            dt = parsedate_to_datetime(date_raw).astimezone(timezone.utc)
        except (TypeError, ValueError):
            continue
        if dt > now + timedelta(days=2) or now - dt > timedelta(days=240):
            continue
        headline = re.sub(r"^\s*[A-Za-z][A-Za-z0-9 /-]{1,24}?\s+20\d\d\s*[:：\-–]\s*", "", title).strip()
        venue = f"{conf['name']} {conf['year']}"
        abstract = desc or title
        out.append({
            "source": "asco_post_conferences", "source_name": "The ASCO Post · 会议代表性成果", "source_kind": "conference_news",
            "external_id": f"conf:{link}", "item_type": "conference", "title": title, "abstract": abstract, "summary_en": abstract,
            "authors": [], "venue": venue, "organization": conf["org"],
            "published_at": dt.strftime("%Y-%m-%dT%H:%M:%SZ"), "updated_at": dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "url": link, "nct_id": None, "doi": None, "pmid": None, "conditions": [], "interventions": [],
            "status": "会议报告", "phase_label": "", "enrollment": 0, "trial_results": None, "guideline": None,
            "conference": {**conf, "headline": headline},
            "meta": {"conference_id": conf["id"], "abbr": conf["abbr"], "year": conf["year"], "headline": headline},
        })
    out.sort(key=lambda x: x["published_at"], reverse=True)
    return out[:24]
