"""Validation rules for assignment submissions."""
from urllib.parse import urlparse

REQUIRED_FIELDS = {
    "name": "Student name",
    "regNumber": "Registration number",
    "title": "Assignment title",
    "url": "Submission URL",
}


def is_valid_url(url):
    """A submission URL must be http(s), have a host with a dot, and contain no spaces."""
    if not url or " " in url:
        return False
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and "." in parsed.netloc


def validate_submission(data):
    """Return (is_valid, message) for a submission payload."""
    if not isinstance(data, dict):
        return False, "Invalid payload."

    cleaned = {}
    for field, label in REQUIRED_FIELDS.items():
        value = data.get(field, "")
        value = value.strip() if isinstance(value, str) else ""
        if not value:
            return False, f"{label} is required."
        cleaned[field] = value

    if not is_valid_url(cleaned["url"]):
         return False, "Invalid submission URL."

    return True, "Valid submission."
