"""Medical-specialty taxonomy and deterministic classification."""
from __future__ import annotations

import re
from typing import Any

# id, Chinese label, short label, colour, regex terms (English + Chinese)
SPECIALTIES: list[dict[str, Any]] = [
    {"id": "oncology", "name": "肿瘤", "short": "肿瘤", "color": "#b45309", "patterns": [
        r"\boncolog\w*", r"\bcancer\w*", r"\btumou?rs?\b", r"\bcarcinoma\b", r"\bneoplasms?\b", r"\bmetasta\w*",
        r"\bleukemia\b", r"\blymphoma\b", r"\bmyeloma\b", r"\bbreast cancer\b", r"\blung cancer\b", r"\bcolorectal\b",
        r"肿瘤", r"癌", r"白血病", r"淋巴瘤", r"骨髓瘤", r"转移瘤", r"新辅助", r"辅助治疗",
    ]},
    {"id": "cardiology", "name": "心血管", "short": "心血管", "color": "#dc2626", "patterns": [
        r"\bcardiolog\w*", r"\bcardiovascular\w*", r"\bheart failure\b", r"\bcoronary\b", r"\batrial fibrillation\b",
        r"\bmyocardial\b", r"\bhypertension\b", r"\bstroke\b", r"\btranscatheter\b", r"\bTAVR\b", r"\bPCI\b",
        r"\bstatin\w*", r"\bcardiac\b", r"心血管", r"心力衰竭", r"冠心病", r"心房颤动", r"高血压", r"心肌", r"卒中", r"支架", r"他汀",
    ]},
    {"id": "neurology", "name": "神经", "short": "神经", "color": "#7c3aed", "patterns": [
        r"\bneurolog\w*", r"\bneuroscien\w*", r"\balzheimer\w*", r"\bparkinson\w*", r"\bmultiple sclerosis\b",
        r"\bepilep\w*", r"\bmigraine\b", r"\bdementia\b", r"\bALS\b", r"\bmyasthenia\b", r"\bneuropathy\b",
        r"神经", r"阿尔茨海默", r"帕金森", r"多发性硬化", r"癫痫", r"偏头痛", r"认知障碍", r"痴呆", r"肌萎缩",
    ]},
    {"id": "psychiatry", "name": "精神心理", "short": "精神", "color": "#8b5cf6", "patterns": [
        r"\bpsychiatr\w*", r"\bmental health\b", r"\bdepress\w*", r"\bschizophren\w*", r"\bbipolar\b", r"\banxiety\b",
        r"\bPTSD\b", r"\bautism\b", r"\bADHD\b", r"\bsuicid\w*", r"\baddiction\b", r"\bsubstance use\b",
        r"精神", r"抑郁", r"焦虑", r"双相", r"精神分裂", r"创伤后应激", r"自闭症", r"孤独症", r"注意缺陷", r"成瘾",
    ]},
    {"id": "infectious", "name": "感染性疾病", "short": "感染", "color": "#059669", "patterns": [
        r"\binfect\w*", r"\bsepsis\b", r"\bseptic shock\b", r"\bpneumonia\b", r"\btuberculosis\b", r"\bmalaria\b",
        r"\bHIV\b", r"\bhepatitis [BCDE]\b", r"\binfluenza\b", r"\bCOVID\b", r"\bRSV\b", r"\bantimicrobial\b",
        r"\bantibiotic\w*", r"\bvaccin\w*", r"感染", r"脓毒症", r"脓毒休克", r"肺炎", r"结核", r"疟疾", r"流感", r"新冠", r"疫苗", r"抗生素",
    ]},
    {"id": "endocrinology", "name": "内分泌与代谢", "short": "内分泌", "color": "#ca8a04", "patterns": [
        r"\bendocrin\w*", r"\bdiabet\w*", r"\bobesity\b", r"\bthyroid\b", r"\bosteoporosis\b", r"\bmetabolic syndrome\b",
        r"\binsulin\b", r"\bGLP-1\b", r"\bT2D\b", r"\bpolycystic\b", r"内分泌", r"糖尿病", r"肥胖", r"甲状腺", r"骨质疏松", r"胰岛素", r"代谢综合征",
    ]},
    {"id": "respiratory", "name": "呼吸", "short": "呼吸", "color": "#0891b2", "patterns": [
        r"\brespirat\w*", r"\bpulmon\w*", r"\bCOPD\b", r"\basthma\b", r"\binterstitial lung\b", r"\bpulmonary\b",
        r"\bsleep apnea\b", r"\bbronch\w*", r"呼吸", r"慢阻肺", r"哮喘", r"肺纤维化", r"肺栓塞", r"睡眠呼吸暂停", r"支气管",
    ]},
    {"id": "gastroenterology", "name": "消化与肝病", "short": "消化", "color": "#65a30d", "patterns": [
        r"\bgastro\w*", r"\bhepatolog\w*", r"\bliver\b", r"\bcirrhosis\b", r"\bhepatitis\b", r"\bIBD\b",
        r"\bCrohn\w*", r"\bulcerative colitis\b", r"\bpancreat\w*", r"\bcolorectal\b", r"\bendoscop\w*",
        r"消化", r"肝病", r"肝硬化", r"肝炎", r"炎症性肠病", r"克罗恩", r"溃疡性结肠炎", r"胰腺", r"内镜",
    ]},
    {"id": "nephrology", "name": "肾脏与泌尿", "short": "肾脏", "color": "#2563eb", "patterns": [
        r"\bnephrolog\w*", r"\bkidney\b", r"\brenal\b", r"\bCKD\b", r"\bhemodialysis\b", r"\bdialysis\b",
        r"\bprostate\b", r"\bunged\b", r"kidney", r"肾脏", r"肾衰", r"透析", r"泌尿", r"前列腺", r"膀胱", r"尿路",
    ]},
    {"id": "hematology", "name": "血液", "short": "血液", "color": "#be123c", "patterns": [
        r"\bhematolog\w*", r"\bhaematolog\w*", r"\banemia\b", r"\bhaemophilia\b", r"\bhemophilia\b", r"\bthromb\w*",
        r"\bmyelodysplastic\b", r"\bsickle cell\b", r"\btransfusion\b", r"\bCAR-T\b", r"血液", r"贫血", r"血友病", r"血小板", r"血栓", r"骨髓增生", r"输血", r"细胞治疗",
    ]},
    {"id": "immunology", "name": "免疫与风湿", "short": "免疫", "color": "#0284c7", "patterns": [
        r"\bimmunolog\w*", r"\bautoimmun\w*", r"\brheumat\w*", r"\blupus\b", r"\barthritis\b", r"\bvasculitis\b",
        r"\btransplant\w*", r"\ballerg\w*", r"\bhistamine\b", r"免疫", r"风湿", r"红斑狼疮", r"类风湿", r"血管炎", r"移植", r"过敏",
    ]},
    {"id": "obgyn", "name": "妇产与生殖", "short": "妇产", "color": "#db2777", "patterns": [
        r"\bobstetr\w*", r"\bgynecolog\w*", r"\bpregnan\w*", r"\bendometriosis\b", r"\binfertil\w*", r"\bIVF\b",
        r"\bmaternal\b", r"\bpostpartum\b", r"\bovarian\b", r"\bmenopause\b", r"妇产", r"妊娠", r"孕妇", r"子宫内膜", r"不孕", r"生殖", r"卵巢", r"产后", r"更年期",
    ]},
    {"id": "pediatrics", "name": "儿科", "short": "儿科", "color": "#0891b2", "patterns": [
        r"\bpediatr\w*", r"\bpaediatr\w*", r"\bneonat\w*", r"\binfant\w*", r"\bchildren\b", r"\bchildhood\b",
        r"\badolescen\w*", r"\bpreterm\b", r"\bcongenital\b", r"儿科", r"新生儿", r"儿童", r"婴儿", r"早产", r"青少年", r"先天性",
    ]},
    {"id": "ophthalmology", "name": "眼科", "short": "眼科", "color": "#4f46e5", "patterns": [
        r"\bophthalm\w*", r"\bretina\w*", r"\bcataract\b", r"\bglaucoma\b", r"\bmacular\b", r"\bmyopia\b",
        r"\bcornea\w*", r"\bvisual acuity\b", r"\bdiabetic retinopathy\b", r"眼科", r"视网膜", r"白内障", r"青光眼", r"黄斑", r"近视", r"角膜", r"视力",
    ]},
    {"id": "dermatology", "name": "皮肤", "short": "皮肤", "color": "#c026d3", "patterns": [
        r"\bdermatolog\w*", r"\bpsoriasis\b", r"\batopic dermatitis\b", r"\beczema\b", r"\bacne\b", r"\bmelanoma\b",
        r"\balopecia\b", r"\bskin\b", r"皮肤", r"银屑病", r"特应性皮炎", r"湿疹", r"痤疮", r"黑色素瘤", r"脱发",
    ]},
    {"id": "orthopedics", "name": "骨科与运动", "short": "骨科", "color": "#57534e", "patterns": [
        r"\borthop\w*", r"\bosteoarthritis\b", r"\bfracture\w*", r"\bspine\b", r"\barthroplasty\b", r"\bsarcopenia\b",
        r"\bsports medicine\b", r"\bjoint replacement\b", r"骨科", r"骨折", r"关节", r"脊柱", r"置换", r"骨质疏松", r"运动医学", r"肌腱",
    ]},
    {"id": "surgery_critical", "name": "外科与重症", "short": "外科重症", "color": "#0f766e", "patterns": [
        r"\bsurg\w*", r"\banesthes\w*", r"\banaesthes\w*", r"\bintensive care\b", r"\bcritical care\b", r"\bICU\b",
        r"\bperioperativ\w*", r"\bpostoperativ\w*", r"\btransplant\w*", r"\btrauma\b", r"\bemergency medicine\b",
        r"外科", r"麻醉", r"重症", r"围术期", r"术后", r"创伤", r"急诊", r"抢救", r"移植",
    ]},
    {"id": "public_health", "name": "全科与公卫", "short": "全科公卫", "color": "#15803d", "patterns": [
        r"\bpublic health\b", r"\bprimary care\b", r"\bprevent\w*", r"\bscreening\b", r"\bvaccinat\w*", r"\bhealth policy\b",
        r"\bhealth system\w*", r"\bepidemiolog\w*", r"\bsocial determin\w*",
        r"全科", r"公共卫生", r"预防", r"筛查", r"健康政策", r"卫生系统", r"流行病", r"慢病管理",
    ]},
]

_COMPILED = {s["id"]: [re.compile(p, re.I) for p in s["patterns"]] for s in SPECIALTIES}


def classify_specialty(*parts: str) -> tuple[str, float]:
    text = "\n".join(p for p in parts if p)
    scores: list[tuple[float, str]] = []
    for spec in SPECIALTIES:
        score = 0.0
        for rx in _COMPILED[spec["id"]]:
            hits = rx.findall(text)
            if hits:
                score += len(hits) if len(hits) < 4 else 4
        scores.append((score, spec["id"]))
    scores.sort(reverse=True)
    best, sid = scores[0]
    if best <= 0:
        return "general", 0.0
    second = scores[1][0] if len(scores) > 1 else 0
    confidence = round(min(0.98, 0.35 + 0.13 * best + 0.08 * max(0, best - second)), 2)
    return sid, confidence


SPECIALTY_MAP = {s["id"]: s for s in SPECIALTIES}
SPECIALTY_MAP["general"] = {"id": "general", "name": "综合 / 其他", "short": "综合", "color": "#64748b", "patterns": []}


def specialty_meta(sid: str) -> dict[str, Any]:
    s = SPECIALTY_MAP.get(sid) or SPECIALTY_MAP["general"]
    return {"id": s["id"], "name": s["name"], "short": s["short"], "color": s["color"]}
