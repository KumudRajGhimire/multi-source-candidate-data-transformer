from datetime import datetime
from models import CandidateRecord

def _mon_diff(st: str, en: str) -> int:
    try:
        sy, sm = map(int, st.split('-'))
        ey, em = map(int, en.split('-'))
        return (ey - sy) * 12 + (em - sm)
    except Exception:
        return 0

def derive(rec: CandidateRecord) -> dict:
    yrs = None
    if rec.experience:
        ranges = []
        for ex in rec.experience:
            if ex.start:
                en = ex.end or datetime.now().strftime("%Y-%m")
                ranges.append([ex.start, en])
        if ranges:
            ranges.sort(key=lambda x: x[0])
            mrg = [ranges[0]]
            for c in ranges[1:]:
                p = mrg[-1]
                if c[0] <= p[1]:
                    p[1] = max(p[1], c[1])
                else:
                    mrg.append(c)
            mos = sum(_mon_diff(r[0], r[1]) for r in mrg)
            yrs = round(mos / 12.0, 1)

    c_vals = []
    wts = []
    
    def _add_c(evs, wt, base=0):
        if not evs: return
        t_wts = {1: 1.0, 2: 0.9, 3: 0.75}
        c = 0.0
        for e in evs:
            cf = e.parse_quality * t_wts.get(e.tier, 0.75)
            if hasattr(e, 'corroborated_by'):
                cf += 0.05 * len(e.corroborated_by)
            c += min(1.0, cf)
        c_vals.append(base + (c / len(evs)) * wt)
        wts.append(wt)
        
    _add_c([rec.full_name] if rec.full_name else [], 2)
    _add_c(rec.emails, 2)
    _add_c(rec.phones, 1)
    _add_c([rec.headline] if rec.headline else [], 1)
    
    if rec.skills:
        c = sum(s.confidence for s in rec.skills) / len(rec.skills)
        c_vals.append(c * 1)
        wts.append(1)
        
    if rec.experience:
        c_vals.append(1.0 * 2)
        wts.append(2)
        
    if rec.education:
        c_vals.append(1.0 * 1)
        wts.append(1)
        
    oc = sum(c_vals) / sum(wts) if wts else 0.0
    return {"years_experience": yrs, "overall_confidence": round(oc, 3)}
