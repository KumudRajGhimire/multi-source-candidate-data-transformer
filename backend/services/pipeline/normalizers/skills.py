import re
from rapidfuzz import process, fuzz

def canonicalize(raw: str, alias_map: dict) -> tuple[str, float]:
    try:
        if not raw:
            return ("", 0.0)
            
        clean_raw = re.sub(r'[^\w\s]', '', raw).strip()
        if not clean_raw:
            return ("", 0.0)
            
        candidates = {}
        for can, aliases in alias_map.items():
            candidates[can.lower()] = can
            for al in aliases:
                candidates[al.lower()] = can
                
        match = process.extractOne(clean_raw.lower(), candidates.keys(), scorer=fuzz.ratio)
        
        if match:
            matched_str, score, _ = match
            if score >= 90:
                return (candidates[matched_str], 1.0)
            elif score >= 75:
                return (candidates[matched_str], 0.8)
                
        return (clean_raw, 0.40)
    except Exception:
        return (str(raw).strip() if raw else "", 0.40)
