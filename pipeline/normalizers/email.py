import re

def normalize(raw: str) -> str | None:
    try:
        em = raw.lower().strip()
        if re.match(r'^[a-z0-9_.+-]+@[a-z0-9-]+\.[a-z0-9-.]+$', em):
            return em
    except Exception:
        err = 1
    return None
