import bleach
import re
from app.utils.logger import get_logger

logger = get_logger("sanitizer")


def sanitize_string(value: str, max_length: int = 255) -> str:
    """Sanitize string input — remove HTML, scripts, SQL injection."""
    if not value:
        return value

    # Strip HTML tags
    cleaned = bleach.clean(value, tags=[], strip=True)

    # Remove SQL injection patterns
    sql_patterns = [
        r"(\bDROP\b|\bDELETE\b|\bINSERT\b|\bUPDATE\b|\bSELECT\b)",
        r"(--|;|\/\*|\*\/)",
        r"(\bOR\b\s+\d+\s*=\s*\d+)",
        r"(\bAND\b\s+\d+\s*=\s*\d+)",
    ]
    for pattern in sql_patterns:
        if re.search(pattern, cleaned, re.IGNORECASE):
            logger.warning(f"⚠️ SQL injection attempt detected: {cleaned[:50]}")
            cleaned = re.sub(pattern, "", cleaned, flags=re.IGNORECASE)

    # Remove XSS patterns
    xss_patterns = [
        r"<script.*?>.*?</script>",
        r"javascript:",
        r"on\w+\s*=",
        r"eval\s*\(",
    ]
    for pattern in xss_patterns:
        if re.search(pattern, cleaned, re.IGNORECASE):
            logger.warning(f"⚠️ XSS attempt detected: {cleaned[:50]}")
            cleaned = re.sub(pattern, "", cleaned, flags=re.IGNORECASE)

    # Truncate to max length
    return cleaned[:max_length].strip()


def sanitize_filename(filename: str) -> str:
    """Sanitize uploaded filename."""
    # Only allow alphanumeric, dots, dashes, underscores
    clean = re.sub(r"[^a-zA-Z0-9._-]", "_", filename)
    # Prevent path traversal
    clean = clean.replace("..", "").replace("/", "").replace("\\", "")
    return clean[:255]


def sanitize_number(value, min_val=None, max_val=None):
    """Sanitize numeric input."""
    try:
        num = float(value)
        if min_val is not None and num < min_val:
            return min_val
        if max_val is not None and num > max_val:
            return max_val
        return num
    except (ValueError, TypeError):
        return 0.0