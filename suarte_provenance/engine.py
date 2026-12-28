"""Deterministic evidence triage. No automatic attribution, valuation or web requests."""
from __future__ import annotations
from datetime import date
import math
import re
import unicodedata
from collections import defaultdict
from typing import Any
from urllib.parse import urlparse

UNITS = {"mm": 1.0, "cm": 10.0, "m": 1000.0, "in": 25.4}
MEDIA = {
    "graphite": ("graphite", "pencil graphite", "mine de plomb", "matita", "bleistift"),
    "charcoal": ("charcoal", "fusain", "carboncino", "kohle"),
    "black chalk": ("black chalk", "pierre noire", "pietra nera", "schwarze kreide"),
    "watercolor": ("watercolor", "watercolour", "aquarelle", "acquerello", "aquarell"),
    "oil": ("oil", "huile", "olio", "ol"),
    "pen and ink": ("pen and ink", "plume et encre", "penna e inchiostro", "feder und tinte"),
    "red chalk": ("red chalk", "sanguine", "sanguigna", "rotel"),
}

def normalized(value: str) -> str:
    """Case/accent/punctuation folding. Never translates titles or infers authorship."""
    s = unicodedata.normalize("NFKD", value).casefold()
    s = "".join(c for c in s if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^\w]+", " ", s, flags=re.UNICODE).split())

def media_key(value: str) -> str:
    key = normalized(value)
    for k, synonyms in MEDIA.items():
        if key in {normalized(x) for x in synonyms}:
            return k
    return key

def require_text(obj: dict, key: str, where: str) -> str:
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where}.{key} must be a non-empty string")
    return value.strip()

def numeric(v: Any, where: str) -> float:
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0:
        raise ValueError(f"{where} must be a finite positive number")
    return float(v)

def dimensions_mm(dim: dict) -> tuple[float,float]:
    if not isinstance(dim, dict):
        raise ValueError("dimensions must be an object")
    unit = dim.get("unit")
    if unit not in UNITS:
        raise ValueError("dimensions.unit must be mm, cm, m or in")
    factor = UNITS[unit]
    return (numeric(dim.get("height"), "dimensions.height") * factor,
            numeric(dim.get("width"), "dimensions.width") * factor)

def date_interval(value: Any) -> tuple[date,date]:
    """Accept an exact ISO day or an explicitly approximate year/range. Never guess."""
    if isinstance(value, bool):
        raise ValueError("date cannot be boolean")
    if isinstance(value, int):
        return date(value,1,1), date(value,12,31)
    if isinstance(value,str):
        if re.fullmatch(r"\d{4}", value):
            return date_interval(int(value))
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            raise ValueError(f"unsupported date: {value!r}; use YYYY, YYYY-MM-DD or range")
        d = date.fromisoformat(value)
        return d,d
    if isinstance(value,dict):
        if set(value) != {"from", "to"}:
            raise ValueError("range must have from and to")
        lo = date_interval(value["from"])[0]
        hi = date_interval(value["to"])[1]
        if lo > hi:
            raise ValueError("date range is reversed")
        return lo,hi
    raise ValueError("date must be a year, ISO date, or range object")

def _array(obj: dict, field: str, where: str):
    value = obj.get(field, [])
    if not isinstance(value, list):
        raise ValueError(f"{where}.{field} must be an array")
    return value

def _dict(value: Any, where: str) -> dict:
    if not isinstance(value, dict):
        raise ValueError(f"{where} must be an object")
    return value

def validate_document(doc: Any) -> dict:
    doc = _dict(doc, "document")
    if doc.get("schema_version") != 1:
        raise ValueError("schema_version must be 1")
    sources = {}
    for i, raw in enumerate(_array(doc,"sources","document")):
        s = _dict(raw,f"sources[{i}]")
        sid = require_text(s,"id","source")
        if sid in sources:
            raise ValueError(f"duplicate source id: {sid}")
        require_text(s,"label","source")
        require_text(s,"family","source")
        url = s.get("url")
        if url is not None and (not isinstance(url,str) or urlparse(url).scheme not in {"https","http"} or not urlparse(url).netloc):
            raise ValueError("source URL must be an http/https link")
        sources[sid] = s
    def cite(ob: dict, where: str):
        sid = require_text(ob,"source_id",where)
        if sid not in sources:
            raise ValueError(f"{where}: unknown source {sid}")
        require_text(ob,"locator",where)
    ids = set()
    for i, raw in enumerate(_array(doc,"records","document")):
        r = _dict(raw,f"records[{i}]")
        rid = require_text(r,"id","record")
        if rid in ids:
            raise ValueError(f"duplicate record id: {rid}")
        ids.add(rid)
        require_text(r,"label","record")
        cite(r,"record")
        for field in ("creator","title","medium","support"):
            if field in r and r[field] is not None:
                require_text(r,field,"record")
        if r.get("dimensions") is not None:
            dimensions_mm(r["dimensions"])
            if r["dimensions"].get("scope","sheet") not in {"sheet","image","frame","unknown"}:
                raise ValueError("dimensions.scope must be sheet, image, frame or unknown")
        for item in _array(r,"identifiers","record"):
            _dict(item,"identifier")
            for key in ("namespace","value"):
                require_text(item,key,"identifier")
        for ins in _array(r,"inscriptions","record"):
            _dict(ins,"inscription")
            require_text(ins,"text","inscription")
            if ins.get("side") not in {"recto","verso","unknown"}:
                raise ValueError("inscription.side must be recto, verso or unknown")
            if ins.get("kind") not in {"signature","collector_mark","inventory","annotation","other"}:
                raise ValueError("inscription.kind must be specified")
        for k in ("creation_date",):
            if r.get(k) is not None:
                date_interval(r[k])
        for raw_event in _array(r,"events","record"):
            ev = _dict(raw_event,"event")
            if ev.get("type") not in {"ownership","sale","exhibition","publication","other"}:
                raise ValueError("event.type invalid")
            require_text(ev,"party","event")
            date_interval(ev.get("date"))
            cite(ev,"event")
            if "exclusive" in ev and not isinstance(ev["exclusive"],bool):
                raise ValueError("event.exclusive must be boolean")
    if not ids:
        raise ValueError("at least one record is required")
    return doc

def _ref(record: dict) -> dict:
    return {"record_id": record["id"], "source_id": record["source_id"], "locator": record["locator"]}

def compare(a: dict, b: dict, sources: dict, tolerance_mm: float=2.0) -> dict:
    if not math.isfinite(tolerance_mm) or tolerance_mm < 0:
        raise ValueError("tolerance_mm must be finite and non-negative")
    evidence = []
    def add(code, status, detail, weight="context", refs=None):
        evidence.append({"code":code,"status":status,"weight":weight,"detail":detail,
                         "references":refs or [_ref(a),_ref(b)]})
    independent = sources[a["source_id"]]["family"] != sources[b["source_id"]]["family"]
    if independent:
        add("source_family","support","Records have different declared source families; independence still requires a researcher check.")
    else:
        add("source_family","unknown","Same declared source family: duplicated or derivative descriptions are not independent support.")
    ai = defaultdict(set); bi = defaultdict(set)
    for target, rec in [(ai,a),(bi,b)]:
        for i in rec.get("identifiers",[]):
            target[normalized(i["namespace"])].add(normalized(i["value"]))
    for ns in sorted(set(ai)&set(bi)):
        both=ai[ns]&bi[ns]
        if both:
            add("identifier","support",f"Shared identifier in namespace {ns}: {', '.join(sorted(both))}.","anchor")
        else:
            add("identifier","conflict",f"Different stated identifiers in namespace {ns}; check renumbering or transcription.","strong")
    # Titles, artist names, medium descriptions are useful context but never unique identifiers.
    for field in ("creator","title","medium","support"):
        va,vb=a.get(field),b.get(field)
        if va is None or vb is None:
            add(field,"unknown",f"{field.capitalize()} missing from at least one record.")
        else:
            f=media_key if field=="medium" else normalized
            equal=f(va)==f(vb)
            add(field,"support" if equal else "review",
                f"{field.capitalize()} wording {'agrees after normalization' if equal else 'differs; translation or catalogue variation may explain it'}.")
    da,db=a.get("dimensions"),b.get("dimensions")
    if da and db:
        sa,sb=da.get("scope","sheet"),db.get("scope","sheet")
        if sa!=sb or sa=="unknown":
            add("dimensions","unknown",f"Dimension scopes differ or unknown ({sa}/{sb}); not directly comparable.")
        else:
            ha,wa=dimensions_mm(da); hb,wb=dimensions_mm(db)
            delta=max(abs(ha-hb),abs(wa-wb))
            if delta<=tolerance_mm:
                add("dimensions","support",f"Ordered height × width agree within {tolerance_mm:g} mm; Δ={delta:g} mm ({sa}).","corroborating")
            elif max(abs(ha-wb),abs(wa-hb))<=tolerance_mm:
                add("dimensions","review","Height and width may have been reversed; orientation must be checked.")
            else:
                add("dimensions","conflict",f"Comparable dimensions differ by up to {delta:g} mm; confirm measurement scope, trimming and transcription.","strong")
    else:
        add("dimensions","unknown","Dimensions missing from at least one record.")
    def inscriptions(rec):
        return {(i["side"],i["kind"],normalized(i["text"])) for i in rec.get("inscriptions",[])}
    for side,kind,value in sorted(inscriptions(a)&inscriptions(b)):
        strong=side in {"verso","recto"} and kind in {"inventory","collector_mark"} and len(value)>=3
        add("inscription","support",f"Shared {kind.replace('_',' ')} on {side}: {value!r}. A copied mark is possible.",
            "corroborating" if strong else "context")
    if not inscriptions(a)&inscriptions(b):
        add("inscription","unknown","No exact common stated inscription; absence in a catalogue is not absence on the work.")
    if a.get("creation_date") is not None and b.get("creation_date") is not None:
        aa,az=date_interval(a["creation_date"]); ba,bz=date_interval(b["creation_date"])
        add("creation_date","support" if max(aa,ba)<=min(az,bz) else "review",
            "Stated creation periods overlap." if max(aa,ba)<=min(az,bz) else "Stated creation periods do not overlap; attribution or dating may differ.")
    for x in a.get("events",[]):
        for y in b.get("events",[]):
            xs,xe=date_interval(x["date"]); ys,ye=date_interval(y["date"])
            overlap=max(xs,ys)<=min(xe,ye)
            refs=[{"record_id":a["id"],"source_id":x["source_id"],"locator":x["locator"]},
                  {"record_id":b["id"],"source_id":y["source_id"],"locator":y["locator"]}]
            if x["type"]==y["type"] and normalized(x["party"])==normalized(y["party"]) and overlap:
                add("event","support",f"Overlapping {x['type']} event for {x['party']}; dates may be approximate.","context",refs)
            elif (x["type"]==y["type"]=="ownership" and x.get("exclusive") and y.get("exclusive")
                  and normalized(x["party"])!=normalized(y["party"]) and overlap):
                add("ownership","review",f"Possible overlapping exclusive ownership: {x['party']} and {y['party']}; verify actual dates and legal status.","strong",refs)
    strong_conflicts=[e for e in evidence if e["status"]=="conflict" or (e["status"]=="review" and e["weight"]=="strong")]
    anchors=[e for e in evidence if e["status"]=="support" and e["weight"]=="anchor"]
    corr=[e for e in evidence if e["status"]=="support" and e["weight"]=="corroborating"]
    similar=any(e["status"]=="support" and e["code"] in {"title","creator","medium"} for e in evidence)
    if strong_conflicts:
        verdict="conflicting_evidence"
    elif independent and anchors and corr:
        verdict="possible_same_object"
    elif similar:
        verdict="related_candidate_only"
    else:
        verdict="insufficient_evidence"
    return {"records":[a["id"],b["id"]],"verdict":verdict,
            "source_families_independent_as_declared":independent,"evidence":evidence,
            "note":"Human review required. No verdict authenticates a work, proves provenance, or assigns probability."}

def review(doc: dict, tolerance_mm: float=2.0) -> dict:
    doc=validate_document(doc)
    sources={s["id"]:s for s in doc["sources"]}
    records=doc["records"]
    pairs=[compare(a,b,sources,tolerance_mm) for i,a in enumerate(records) for b in records[i+1:]]
    events=[]
    for r in records:
        for ev in r.get("events",[]):
            lo,hi=date_interval(ev["date"])
            events.append({**ev,"record_id":r["id"],"earliest":lo.isoformat(),"latest":hi.isoformat()})
    events.sort(key=lambda e:(e["earliest"],e["latest"],e["record_id"]))
    return {"schema_version":1,"title":doc.get("title","Untitled review"),
            "sources":doc["sources"],"records":[{"id":r["id"],"label":r["label"]} for r in records],
            "tolerance_mm":tolerance_mm,"comparisons":pairs,"timeline":events,
            "limitations":["Rule-based triage only; source independence is declared, not verified.",
                           "No automatic authenticity, market value, title translation or source crawling.",
                           "Missing evidence is not negative evidence; timeline gaps are not proof of ownership."]}
