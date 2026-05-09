from app.core.config import settings
from app.core import rate_limiter as _core_rate_limiter
from app.core.rate_limiter import rate_limit

_BUCKETS = _core_rate_limiter._FALLBACK_BUCKETS


auth_login_limiter = rate_limit(
    "auth:login",
    requests=settings.AUTH_LOGIN_RATE_LIMIT_COUNT,
    window=settings.AUTH_LOGIN_RATE_LIMIT_WINDOW_SECONDS,
)

auth_refresh_limiter = rate_limit(
    "auth:refresh",
    requests=settings.AUTH_REFRESH_RATE_LIMIT_COUNT,
    window=settings.AUTH_REFRESH_RATE_LIMIT_WINDOW_SECONDS,
)

auth_logout_limiter = rate_limit(
    "auth:logout",
    requests=settings.AUTH_LOGOUT_RATE_LIMIT_COUNT,
    window=settings.AUTH_LOGOUT_RATE_LIMIT_WINDOW_SECONDS,
)

auth_forgot_password_limiter = rate_limit(
    "auth:forgot-password",
    requests=settings.AUTH_FORGOT_PASSWORD_RATE_LIMIT_COUNT,
    window=settings.AUTH_FORGOT_PASSWORD_RATE_LIMIT_WINDOW_SECONDS,
)

auth_reset_password_limiter = rate_limit(
    "auth:reset-password",
    requests=settings.AUTH_RESET_PASSWORD_RATE_LIMIT_COUNT,
    window=settings.AUTH_RESET_PASSWORD_RATE_LIMIT_WINDOW_SECONDS,
)

auth_change_password_limiter = rate_limit(
    "auth:change-password",
    requests=settings.AUTH_CHANGE_PASSWORD_RATE_LIMIT_COUNT,
    window=settings.AUTH_CHANGE_PASSWORD_RATE_LIMIT_WINDOW_SECONDS,
)

recensement_submit_limiter = rate_limit(
    "recensement:submit",
    requests=settings.RATE_LIMIT_DEFAULT_REQUESTS_PROD,
    window=settings.RATE_LIMIT_DEFAULT_WINDOW_SECONDS,
)

campaign_stats_limiter = rate_limit(
    "campaign:stats",
    requests=settings.RATE_LIMIT_DEFAULT_REQUESTS_PROD,
    window=settings.RATE_LIMIT_DEFAULT_WINDOW_SECONDS,
)
