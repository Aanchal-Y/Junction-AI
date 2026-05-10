"""Input validation helpers."""
import re

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def validate_signup(data: dict) -> tuple[bool, str | None]:
    if not isinstance(data, dict):
        return False, "invalid payload"
    username = (data.get("username") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if len(username) < 3:
        return False, "username must be at least 3 characters"
    if len(username) > 32:
        return False, "username must be at most 32 characters"
    if not re.match(r"^[A-Za-z0-9_.\- ]+$", username):
        return False, "username has invalid characters"
    if not EMAIL_RE.match(email):
        return False, "invalid email"
    if len(password) < 6:
        return False, "password must be at least 6 characters"
    if len(password) > 128:
        return False, "password too long"
    return True, None


def validate_login(data: dict) -> tuple[bool, str | None]:
    if not isinstance(data, dict):
        return False, "invalid payload"
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if not EMAIL_RE.match(email):
        return False, "invalid email"
    if not password:
        return False, "password required"
    return True, None


def validate_saved_location(data: dict) -> tuple[bool, str | None]:
    if not isinstance(data, dict):
        return False, "invalid payload"
    name = (data.get("name") or "").strip()
    if not name or len(name) > 100:
        return False, "invalid name"
    try:
        lat = float(data.get("lat"))
        lon = float(data.get("lon"))
    except (TypeError, ValueError):
        return False, "lat/lon must be numbers"
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return False, "lat/lon out of range"
    return True, None


def sanitize(s, maxlen: int = 200) -> str:
    if not isinstance(s, str):
        return ""
    return s.strip()[:maxlen]
