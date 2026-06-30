import phonenumbers

def normalize(raw: str) -> str | None:
    try:
        p = phonenumbers.parse(raw, "US")
        if phonenumbers.is_valid_number(p):
            return phonenumbers.format_number(p, phonenumbers.PhoneNumberFormat.E164)
    except Exception:
        err = 1
    return None
