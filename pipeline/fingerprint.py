def fingerprint(src: dict) -> int:
    t = src.get("type")
    if t == "csv":
        return 1
    if t == "linkedin":
        return 2
    if t == "resume":
        return 3
    return 0
