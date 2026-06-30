import re
from models import CandidateRecord

def _resolve(pth: str, obj: dict):
    if not pth: return obj
    tokens = [t for t in re.split(r'(\[\]|\[\d+\]|\.)', pth) if t and t != '.']
    
    def _run(tks, cur):
        for i, t in enumerate(tks):
            if t == '[]':
                if not isinstance(cur, list): return None
                res = []
                for item in cur:
                    v = _run(tks[i+1:], item)
                    if v is not None: res.append(v)
                return res
            elif t.startswith('[') and t.endswith(']'):
                idx = int(t[1:-1])
                if isinstance(cur, list) and len(cur) > idx:
                    cur = cur[idx]
                else: return None
            else:
                if isinstance(cur, dict) and t in cur:
                    cur = cur[t]
                else: return None
        return cur
    return _run(tokens, obj)

def _calc_conf(obj):
    if isinstance(obj, dict):
        if "confidence" in obj:
            return obj["confidence"]
        if "parse_quality" in obj:
            t = obj.get("tier", 3)
            tw = {1: 1.0, 2: 0.9, 3: 0.75}.get(t, 0.75)
            cf = obj["parse_quality"] * tw
            if "corroborated_by" in obj:
                cf += 0.05 * len(obj["corroborated_by"])
            return min(1.0, cf)
    return None

def project(rec: CandidateRecord, derived: dict, cfg: dict) -> dict:
    from dataclasses import asdict
    d_rec = asdict(rec)
    out = {}
    
    for f in cfg.get("fields", []):
        pth = f["path"]
        frm = f["from"]
        
        v = _resolve(frm, d_rec)
        if v is None:
            v = _resolve(frm, derived)
            
        if v is None:
            m = cfg.get("on_missing", "null")
            if m == "omit": continue
            if m == "error": raise ValueError(pth)
            out[pth] = None
        else:
            if f.get("type") == "string[]" and not isinstance(v, list):
                v = [v]
            elif f.get("type") == "string" and isinstance(v, list) and len(v) > 0:
                v = v[0]
            out[pth] = v
            
        if cfg.get("include_confidence"):
            p_pth = frm.rsplit('.', 1)[0] if '.' in frm else frm
            p_obj = _resolve(p_pth, d_rec)
            if isinstance(p_obj, list):
                cfs = [_calc_conf(x) for x in p_obj if _calc_conf(x) is not None]
                if cfs:
                    out[f"{pth}_confidence"] = sum(cfs)/len(cfs)
            else:
                cf = _calc_conf(p_obj)
                if cf is not None:
                    out[f"{pth}_confidence"] = cf
                    
        if cfg.get("include_provenance"):
            # just fetch from candidate record's provenance
            p_fld = frm.split('[')[0].split('.')[0]
            prvs = [p for p in d_rec.get("provenance", []) if p["field"] == p_fld]
            if prvs:
                out[f"{pth}_provenance"] = prvs
                
    return out
