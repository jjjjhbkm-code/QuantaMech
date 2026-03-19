from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import Request
from fastapi.responses import JSONResponse

# ── Rate Limiter Instance ─────────────────────────────────────
limiter = Limiter(key_func=get_remote_address)


def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    """Custom rate limit exceeded response."""
    return JSONResponse(
        status_code = 429,
        content     = {
            "error":   "Rate limit exceeded",
            "detail":  f"Too many requests. Limit: {exc.detail}",
            "retry_after": "60 seconds"
        }
    )