import dateparser

def normalize(raw: str) -> str | None:
    if not raw or (isinstance(raw, str) and raw.lower().strip() in ("present", "current", "now")):
        return None
        
    try:
        parsed_date = dateparser.parse(raw.strip())
        if parsed_date:
            return parsed_date.strftime("%Y-%m")
    except Exception:
        pass
        
    return None
