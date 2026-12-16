"""Curated calendar of influential international clinical conferences."""
from __future__ import annotations

# month is the usual annual timing; always verify exact dates on the official site.
CONFERENCES = [
    {"id": "asco", "abbr": "ASCO", "name": "ASCO Annual Meeting", "org": "American Society of Clinical Oncology", "field": "oncology", "month": "5–6 月", "region": "全球 · 美国", "homepage": "https://am.asco.org/"},
    {"id": "esmo", "abbr": "ESMO", "name": "ESMO Congress", "org": "European Society for Medical Oncology", "field": "oncology", "month": "9–10 月", "region": "全球 · 欧洲", "homepage": "https://www.esmo.org/meetings"},
    {"id": "aacr", "abbr": "AACR", "name": "AACR Annual Meeting", "org": "American Association for Cancer Research", "field": "oncology", "month": "4 月", "region": "全球 · 美国", "homepage": "https://www.aacr.org/meeting/aacr-annual-meeting/"},
    {"id": "ash", "abbr": "ASH", "name": "ASH Annual Meeting", "org": "American Society of Hematology", "field": "hematology", "month": "12 月", "region": "全球 · 美国", "homepage": "https://www.hematology.org/meetings/annual-meeting"},
    {"id": "sabcs", "abbr": "SABCS", "name": "San Antonio Breast Cancer Symposium", "org": "SABCS", "field": "oncology", "month": "12 月", "region": "全球 · 美国", "homepage": "https://www.sabcs.org/"},
    {"id": "asco-gi", "abbr": "ASCO GI", "name": "ASCO Gastrointestinal Cancers Symposium", "org": "American Society of Clinical Oncology", "field": "gastroenterology", "month": "1 月", "region": "全球 · 美国", "homepage": "https://am.asco.org/"},
    {"id": "asco-gu", "abbr": "ASCO GU", "name": "ASCO Genitourinary Cancers Symposium", "org": "American Society of Clinical Oncology", "field": "oncology", "month": "2 月", "region": "全球 · 美国", "homepage": "https://am.asco.org/"},
    {"id": "wclc", "abbr": "WCLC", "name": "World Conference on Lung Cancer", "org": "International Association for the Study of Lung Cancer", "field": "respiratory", "month": "9 月", "region": "全球", "homepage": "https://wclc2026.iaslc.org/"},
    {"id": "elcc", "abbr": "ELCC", "name": "European Lung Cancer Congress", "org": "ESMO / IASLC", "field": "respiratory", "month": "3 月", "region": "欧洲", "homepage": "https://www.esmo.org/meetings"},
    {"id": "esmo-gi", "abbr": "ESMO GI", "name": "ESMO World Congress on Gastrointestinal Cancer", "org": "ESMO", "field": "gastroenterology", "month": "6–7 月", "region": "欧洲", "homepage": "https://www.esmo.org/meetings"},
    {"id": "acc", "abbr": "ACC", "name": "ACC Annual Scientific Session", "org": "American College of Cardiology", "field": "cardiology", "month": "3–4 月", "region": "全球 · 美国", "homepage": "https://www.acc.org/education-and-meetings/meetings"},
    {"id": "aha", "abbr": "AHA", "name": "AHA Scientific Sessions", "org": "American Heart Association", "field": "cardiology", "month": "11 月", "region": "全球 · 美国", "homepage": "https://scientificsessions.heart.org/"},
    {"id": "esc", "abbr": "ESC", "name": "ESC Congress", "org": "European Society of Cardiology", "field": "cardiology", "month": "8–9 月", "region": "欧洲", "homepage": "https://www.escardio.org/Congresses-&-Events/ESC-Congress"},
    {"id": "easd", "abbr": "EASD", "name": "EASD Annual Meeting", "org": "European Association for the Study of Diabetes", "field": "endocrinology", "month": "9 月", "region": "欧洲", "homepage": "https://www.easd.org/annual-meeting.html"},
    {"id": "ada", "abbr": "ADA", "name": "ADA Scientific Sessions", "org": "American Diabetes Association", "field": "endocrinology", "month": "6 月", "region": "全球 · 美国", "homepage": "https://professional.diabetes.org/scientific-sessions"},
    {"id": "ats", "abbr": "ATS", "name": "ATS International Conference", "org": "American Thoracic Society", "field": "respiratory", "month": "5 月", "region": "全球 · 美国", "homepage": "https://conference.thoracic.org/"},
    {"id": "ers", "abbr": "ERS", "name": "ERS International Congress", "org": "European Respiratory Society", "field": "respiratory", "month": "9 月", "region": "欧洲", "homepage": "https://www.ersnet.org/congress-and-events/ers-international-congress/"},
    {"id": "easl", "abbr": "EASL", "name": "EASL Congress", "org": "European Association for the Study of the Liver", "field": "gastroenterology", "month": "6 月", "region": "欧洲", "homepage": "https://easlcongress.eu/"},
    {"id": "aasld", "abbr": "AASLD", "name": "AASLD The Liver Meeting", "org": "American Association for the Study of Liver Diseases", "field": "gastroenterology", "month": "11 月", "region": "全球 · 美国", "homepage": "https://www.aasld.org/the-liver-meeting"},
    {"id": "asn", "abbr": "ASN Kidney Week", "name": "ASN Kidney Week", "org": "American Society of Nephrology", "field": "nephrology", "month": "10–11 月", "region": "全球 · 美国", "homepage": "https://www.asn-online.org/education/kidneyweek/"},
    {"id": "era", "abbr": "ERA", "name": "ERA Congress", "org": "European Renal Association", "field": "nephrology", "month": "6 月", "region": "欧洲", "homepage": "https://www.era-online.org/en/events/era-congress/"},
    {"id": "eular", "abbr": "EULAR", "name": "EULAR European Congress of Rheumatology", "org": "EULAR", "field": "immunology", "month": "6 月", "region": "欧洲", "homepage": "https://www.eular.org/eular-congress"},
    {"id": "acr", "abbr": "ACR Convergence", "name": "ACR Convergence", "org": "American College of Rheumatology", "field": "immunology", "month": "11 月", "region": "全球 · 美国", "homepage": "https://rheumatology.org/ACR-Convergence"},
    {"id": "aan", "abbr": "AAN", "name": "AAN Annual Meeting", "org": "American Academy of Neurology", "field": "neurology", "month": "4 月", "region": "全球 · 美国", "homepage": "https://www.aan.com/events/annual-meeting"},
    {"id": "ean", "abbr": "EAN", "name": "EAN Congress", "org": "European Academy of Neurology", "field": "neurology", "month": "6 月", "region": "欧洲", "homepage": "https://www.ean.org/congress"},
    {"id": "sgo", "abbr": "SGO", "name": "SGO Annual Meeting on Women's Cancer", "org": "Society of Gynecologic Oncology", "field": "obgyn", "month": "3 月", "region": "全球 · 美国", "homepage": "https://www.sgo.org/events/annual-meeting/"},
    {"id": "esgo", "abbr": "ESGO", "name": "ESGO Congress", "org": "European Society of Gynaecological Oncology", "field": "obgyn", "month": "10 月", "region": "欧洲", "homepage": "https://www.esgo.org/congress/"},
    {"id": "esicm", "abbr": "ESICM LIVES", "name": "ESICM LIVES Annual Congress", "org": "European Society of Intensive Care Medicine", "field": "surgery_critical", "month": "10 月", "region": "欧洲", "homepage": "https://www.esicm.org/events/lives/"},
    {"id": "estro", "abbr": "ESTRO", "name": "ESTRO Annual Congress", "org": "European Society for Radiotherapy and Oncology", "field": "oncology", "month": "5 月", "region": "欧洲", "homepage": "https://www.estro.org/Congresses"},
    {"id": "idweek", "abbr": "IDWeek", "name": "IDWeek", "org": "IDSA / SHEA / HIVMA / PIDS", "field": "infectious", "month": "10 月", "region": "全球 · 美国", "homepage": "https://idweek.org/"},
    {"id": "eccmid", "abbr": "ESCMID Global", "name": "ESCMID Global Congress", "org": "European Society of Clinical Microbiology and Infectious Diseases", "field": "infectious", "month": "4 月", "region": "欧洲", "homepage": "https://www.escmid.org/escmid-global/"},
    {"id": "eshre", "abbr": "ESHRE", "name": "ESHRE Annual Meeting", "org": "European Society of Human Reproduction and Embryology", "field": "obgyn", "month": "7 月", "region": "欧洲", "homepage": "https://www.eshre.eu/Annual-Meeting"},
    {"id": "sict", "abbr": "SITC", "name": "SITC Annual Meeting", "org": "Society for Immunotherapy of Cancer", "field": "oncology", "month": "11 月", "region": "全球 · 美国", "homepage": "https://www.sitcancer.org/meetings"},
]

CONFERENCE_MAP = {c["id"]: c for c in CONFERENCES}
ABBR_MAP = {c["abbr"].upper(): c for c in CONFERENCES}


def conference_for(title: str) -> dict[str, str] | None:
    import re
    m = re.match(r"^\s*([A-Za-z][A-Za-z0-9 /-]{1,24}?)\s+(20\d\d)\s*[:：\-–]\s*", title or "")
    if not m:
        return None
    abbr_raw, year = m.group(1).strip(), m.group(2)
    key = abbr_raw.upper()
    c = ABBR_MAP.get(key)
    if not c:
        # normalize variants used by ASCO Post
        lookup = {
            "ASCO GI": "asco-gi", "ASCO GU": "asco-gu", "ESMO GI": "esmo-gi", "ESMO BREAST": "esmo",
            "ASCO BREAKTHROUGH": "asco", "ASCO QUALITY CARE SYMPOSIUM": "asco", "SABCS": "sabcs",
            "ASH": "ash", "ASCO": "asco", "ESMO": "esmo", "AACR": "aacr", "ASTRO": "estro",
            "WCLC": "wclc", "ELCC": "elcc", "SITC": "sict", "IDWEEK": "idweek", "ESMO ASIA": "esmo",
            "ESMO WORLD GI": "esmo-gi", "SGO": "sgo", "ESGO": "esgo", "ASCO GENITOURINARY": "asco-gu",
        }
        cid = lookup.get(key)
        c = CONFERENCE_MAP.get(cid) if cid else None
    if not c:
        return None
    return {**c, "year": year, "prefix": abbr_raw}
