import re

def normalize(raw: str) -> str | None:
    if not raw or (isinstance(raw, str) and raw.lower().strip() in ("present", "current")):
        return None
        
    try:
        m = re.match(r'^(?:(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+)?(\d{4})$', raw.lower().strip())
        if m:
            mo = m.group(1)
            yr = m.group(2)
            if not mo:
                return f"{yr}-01"
            mo_map = {"jan":"01", "feb":"02", "mar":"03", "apr":"04", "may":"05", "jun":"06",
                      "jul":"07", "aug":"08", "sep":"09", "oct":"10", "nov":"11", "dec":"12"}
            return f"{yr}-{mo_map[mo]}"
            
        m2 = re.match(r'^(\d{4})-(\d{2})$', raw.strip())
        if m2:
            return raw.strip()
            
        m3 = re.match(r'^(\d{4})$', raw.strip())
        if m3:
            return f"{m3.group(1)}-01"
            
        m4 = re.match(r'^(\d{2})/(\d{4})$', raw.strip())
        if m4:
            return f"{m4.group(2)}-{m4.group(1)}"
    except Exception:
        err = 1
    return None
