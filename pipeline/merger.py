import re
from models import CandidateRecord, Evidence, SkillEntry, ExperienceEntry, EducationEntry, ProvenanceEntry

def _overlap(s1: str, s2: str) -> float:
    t1 = set(re.split(r'[^a-zA-Z0-9]', (s1 or "").lower())) - {""}
    t2 = set(re.split(r'[^a-zA-Z0-9]', (s2 or "").lower())) - {""}
    u = t1 | t2
    return len(t1 & t2) / len(u) if u else 0.0

def _date_ovlp(st1: str, en1: str | None, st2: str, en2: str | None) -> bool:
    if not st1 and not st2: return True
    if not st1 or not st2: return False
    e1 = en1 or "9999-99"
    e2 = en2 or "9999-99"
    return max(st1, st2) <= min(e1, e2)

def _vote(evs: list[Evidence], fld: str, prov: list[ProvenanceEntry]) -> Evidence | None:
    if not evs: return None
    v = set(str(e.value) for e in evs)
    if len(v) == 1:
        fst = evs[0]
        fst.corroborated_by = list(set([e.source for e in evs] + fst.corroborated_by))
        fst.parse_quality = min(1.0, fst.parse_quality + 0.15)
        return fst
    evs.sort(key=lambda x: (x.tier, x.parse_quality), reverse=True)
    prov.append(ProvenanceEntry(fld, evs[0].source, "conflict_resolved"))
    return evs[0]

def merge(records: list[CandidateRecord]) -> CandidateRecord:
    cid = next((r.candidate_id for r in records if r.candidate_id), "")
    
    prov = []
    for r in records:
        prov.extend(r.provenance)
        
    fn = _vote([r.full_name for r in records if r.full_name], "full_name", prov)
    hl = _vote([r.headline for r in records if r.headline], "headline", prov)
    loc = _vote([r.location for r in records if r.location], "location", prov)
    
    em_d = {}
    for r in records:
        for e in r.emails:
            k = str(e.value).lower()
            if k not in em_d or e.parse_quality > em_d[k].parse_quality:
                em_d[k] = e
    ems = list(em_d.values())
    
    ph_d = {}
    for r in records:
        for p in r.phones:
            if p.value not in ph_d or p.parse_quality > ph_d[p.value].parse_quality:
                ph_d[p.value] = p
    phs = list(ph_d.values())
    
    lnks = {}
    for r in records:
        lnks.update(r.links)
        
    sk_d = {}
    for r in records:
        for s in r.skills:
            if s.name not in sk_d:
                sk_d[s.name] = []
            sk_d[s.name].append(s)
            
    sks = []
    for nm, sl in sk_d.items():
        c_avg = sum(s.confidence for s in sl) / len(sl)
        c_fin = min(1.0, c_avg + 0.05 * (len(sl) - 1))
        srcs = list(set(src for s in sl for src in s.sources))
        sks.append(SkillEntry(nm, c_fin, srcs))
        
    al_exps = []
    for r in records:
        for e in r.experience:
            al_exps.append(e)
            
    m_exps = []
    for ex in al_exps:
        matched = False
        for mx in m_exps:
            if _overlap(ex.company, mx.company) > 0.8 and _date_ovlp(ex.start, ex.end, mx.start, mx.end):
                matched = True
                mx.start = min(mx.start, ex.start) if mx.start and ex.start else (mx.start or ex.start)
                el = [e for e in (mx.end, ex.end) if e]
                mx.end = max(el) if el and (None not in (mx.end, ex.end)) else None
                if len(ex.summary or "") > len(mx.summary or ""):
                    mx.summary = ex.summary
                if mx.title != ex.title:
                    mx.title = f"{mx.title} / {ex.title}"
                prov.append(ProvenanceEntry("experience", "multiple", "merged"))
                break
        if not matched:
            m_exps.append(ex)
            
    ed_d = {}
    for r in records:
        for e in r.education:
            k = f"{e.institution}|{e.degree}"
            ed_d[k] = e
    edus = list(ed_d.values())
    
    return CandidateRecord(cid, fn, ems, phs, loc, lnks, hl, sks, m_exps, edus, prov)
