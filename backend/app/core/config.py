from pydantic_settings import BaseSettings

# These are dev-only origins. In production they must be replaced via CORS_ALLOWED_ORIGINS env var.
_DEV_CORS_DEFAULTS = (
    "http://localhost:3000,http://127.0.0.1:3000,http://localhost:8000,http://127.0.0.1:8000,"
    "http://localhost:5500,http://127.0.0.1:5500,"
    "http://localhost:8080,http://127.0.0.1:8080,"
    "http://localhost,http://127.0.0.1,"
    "https://localhost,https://127.0.0.1"
)


class Settings(BaseSettings):

    # APP
    PROJECT_NAME: str = "Recensement Agricole API"
    API_PREFIX: str = "/api"
    APP_ENV: str = "development"  # development | production
    # Comma-separated list — override via CORS_ALLOWED_ORIGINS in .env for production
    CORS_ALLOWED_ORIGINS: str = _DEV_CORS_DEFAULTS

    # DATABASE
    DATABASE_URL: str
    RUN_SEED_ON_STARTUP: bool = True

    # JWT
    JWT_SECRET: str | None = None
    # Legacy compatibility (deprecated): keep support for existing .env files.
    JWT_SECRET_KEY: str | None = None
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    PASSWORD_RESET_TOKEN_EXPIRE_MINUTES: int = 15

    # AUTH COOKIES
    ACCESS_TOKEN_COOKIE_NAME: str = "access_token"
    REFRESH_TOKEN_COOKIE_NAME: str = "refresh_token"
    COOKIE_PATH: str = "/"
    COOKIE_DOMAIN: str | None = None
    COOKIE_SAMESITE_DEV: str = "lax"
    COOKIE_SAMESITE_PROD: str = "none"

    # SECURITY HEADERS
    SECURITY_HEADERS_ENABLED: bool = True
    # H-4: CSP hardened — `unsafe-eval` removed; connect-src narrowed (no bare `http:`).
    # `unsafe-inline` retained: SPA uses inline <script> tags (removing requires full refactor).
    SECURITY_CSP: str = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
        "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
        "img-src 'self' data: blob: https:; "
        "font-src 'self' data:; "
        "connect-src 'self' https: wss:; "
        "frame-ancestors 'none'; "
        "base-uri 'self'; "
        "form-action 'self'"
    )
    SECURITY_HSTS_MAX_AGE: int = 31536000

    # REDIS / DISTRIBUTED RATE LIMIT
    REDIS_HOST: str = "127.0.0.1"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str | None = None
    REDIS_URL: str | None = None
    REDIS_SSL: bool = False
    RATE_LIMIT_USE_REDIS: bool = True
    RATE_LIMIT_DEFAULT_REQUESTS_PROD: int = 100
    RATE_LIMIT_DEFAULT_REQUESTS_DEV: int = 200
    RATE_LIMIT_DEFAULT_WINDOW_SECONDS: int = 60

    # PASSWORD POLICY
    PASSWORD_MIN_LENGTH: int = 12
    PASSWORD_MAX_LENGTH: int = 128
    PASSWORD_REQUIRE_UPPERCASE: bool = True
    PASSWORD_REQUIRE_LOWERCASE: bool = True
    PASSWORD_REQUIRE_DIGIT: bool = True
    PASSWORD_REQUIRE_SPECIAL: bool = True
    PASSWORD_ALLOW_SPACES: bool = False
    PASSWORD_DISALLOW_COMMON: bool = True

    # RATE LIMITING (per IP)
    AUTH_LOGIN_RATE_LIMIT_COUNT: int = 5
    AUTH_LOGIN_RATE_LIMIT_WINDOW_SECONDS: int = 60
    AUTH_REFRESH_RATE_LIMIT_COUNT: int = 30
    AUTH_REFRESH_RATE_LIMIT_WINDOW_SECONDS: int = 60
    AUTH_LOGOUT_RATE_LIMIT_COUNT: int = 30
    AUTH_LOGOUT_RATE_LIMIT_WINDOW_SECONDS: int = 60
    AUTH_FORGOT_PASSWORD_RATE_LIMIT_COUNT: int = 3
    AUTH_FORGOT_PASSWORD_RATE_LIMIT_WINDOW_SECONDS: int = 600
    AUTH_RESET_PASSWORD_RATE_LIMIT_COUNT: int = 5
    AUTH_RESET_PASSWORD_RATE_LIMIT_WINDOW_SECONDS: int = 600
    AUTH_CHANGE_PASSWORD_RATE_LIMIT_COUNT: int = 5
    AUTH_CHANGE_PASSWORD_RATE_LIMIT_WINDOW_SECONDS: int = 600

    # PASSWORD RESET
    FRONTEND_RESET_PASSWORD_URL: str | None = None

    # SMTP
    SMTP_HOST: str | None = None
    SMTP_PORT: int = 587
    SMTP_USERNAME: str | None = None
    SMTP_PASSWORD: str | None = None
    SMTP_FROM_EMAIL: str | None = None
    SMTP_USE_TLS: bool = True

    class Config:
        env_file = ".env"
        extra = "ignore"

    def validate_required_settings(self) -> None:
        # Backward-compatible normalization for older env variable names.
        if (not self.JWT_SECRET) and self.JWT_SECRET_KEY:
            self.JWT_SECRET = self.JWT_SECRET_KEY

        # Local fallback to avoid blocking startup when this URL is not configured yet.
        if not self.FRONTEND_RESET_PASSWORD_URL:
            self.FRONTEND_RESET_PASSWORD_URL = "http://localhost:5500/reset-password.html"

        required = {
            "DATABASE_URL": self.DATABASE_URL,
            "JWT_SECRET": self.JWT_SECRET,
            "FRONTEND_RESET_PASSWORD_URL": self.FRONTEND_RESET_PASSWORD_URL,
        }
        for key, value in required.items():
            if value is None or not str(value).strip():
                raise ValueError(f"{key} must be set in environment or .env")

        if self.JWT_SECRET in {"CHANGE_THIS_SECRET", "CHANGE_ME", "changeme"}:
            raise ValueError("JWT_SECRET must not use an insecure placeholder value")

        if self.is_production:
            # Block startup if CORS is still using the insecure dev defaults in production.
            if self.CORS_ALLOWED_ORIGINS.strip() == _DEV_CORS_DEFAULTS.strip():
                raise ValueError(
                    "CORS_ALLOWED_ORIGINS must be explicitly set in production. "
                    "The default localhost origins are not allowed in production mode."
                )
            # Warn if any localhost origins are present in an explicit prod config.
            prod_origins = [o.strip() for o in self.CORS_ALLOWED_ORIGINS.split(",") if o.strip()]
            unsafe = [o for o in prod_origins if "localhost" in o or "127.0.0.1" in o]
            if unsafe:
                import logging as _logging
                _logging.getLogger(__name__).warning(
                    "SECURITY WARNING: CORS_ALLOWED_ORIGINS contains localhost/127.0.0.1 "
                    f"in production mode: {unsafe}"
                )

    @property
    def is_production(self) -> bool:
        return str(self.APP_ENV).lower() == "production"

    @property
    def cors_origins(self) -> list[str]:
        """Parsed list of allowed CORS origins."""
        return [o.strip() for o in self.CORS_ALLOWED_ORIGINS.split(",") if o.strip()]

    @property
    def cors_allow_credentials(self) -> bool:
        """Only allow credentials when origins are explicit (non-wildcard) production origins."""
        return "*" not in self.cors_origins

    @property
    def cookie_secure(self) -> bool:
        return self.is_production

    @property
    def cookie_samesite(self) -> str:
        return self.COOKIE_SAMESITE_PROD if self.is_production else self.COOKIE_SAMESITE_DEV

    @property
    def redis_connection_url(self) -> str:
        if self.REDIS_URL and self.REDIS_URL.strip():
            return self.REDIS_URL

        scheme = "rediss" if self.REDIS_SSL else "redis"
        auth = ""
        if self.REDIS_PASSWORD:
            auth = f":{self.REDIS_PASSWORD}@"
        return f"{scheme}://{auth}{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"


settings = Settings()
settings.validate_required_settings()
