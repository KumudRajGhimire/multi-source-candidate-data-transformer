from email_validator import validate_email, EmailNotValidError

def normalize(raw: str) -> str | None:
    try:
        valid = validate_email(raw, check_deliverability=False)
        return valid.normalized
    except EmailNotValidError:
        return None
    except Exception:
        return None
