import re

def canonicalize(raw: str, alias_map: dict) -> tuple[str, float]:
    try:
        if not raw:
            return ("", 0.40)
            
        for can, al in alias_map.items():
            if raw == can or raw in al:
                return (can, 1.0)
                
        r_low = raw.strip().lower()
        for can, al in alias_map.items():
            if r_low == can.lower() or any(r_low == a.lower() for a in al):
                return (can, 0.95)
                
        r_suf = re.sub(r'( programming| development|3|\.js)$', '', r_low)
        for can, al in alias_map.items():
            if r_suf == can.lower() or any(r_suf == a.lower() for a in al):
                return (can, 0.80)
                
        return (raw.strip(), 0.40)
    except Exception:
        return (str(raw).strip() if raw else "", 0.40)
