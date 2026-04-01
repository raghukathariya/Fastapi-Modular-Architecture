from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    # Application
    env: str = "development"
    port: int = 8000
    route_prefix: str = "/api"
    # Comma-separated allowed CORS origins (e.g. "https://app.example.com,https://admin.example.com")
    # Use "*" for development only; restrict in production
    cors_origins: str = "*"
    # Disable OpenAPI docs in production (set True to hide /docs, /redoc)
    disable_docs_in_production: bool = True
    # Allowed hosts for TrustedHostMiddleware (comma-separated, empty = disabled)
    allowed_hosts: str = ""

    # Security - Rate limiting
    rate_limit_auth: str = "5/minute"  # login, register, forgot-password
    rate_limit_default: str = "100/minute"  # general API
    rate_limit_enabled: bool = True

    # Security - Password policy (set PASSWORD_REQUIRE_*=false to relax in dev)
    password_min_length: int = 8
    password_require_uppercase: bool = True
    password_require_lowercase: bool = True
    password_require_digit: bool = True
    password_require_special: bool = True
    password_max_length: int = 128  # Prevent DoS via huge passwords

    # PostgreSQL
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_user: str = "postgres"
    postgres_password: str = "postgres"
    postgres_db: str = "fastapi_db"
    postgres_uri: str | None = None

    # MongoDB
    mongodb_host: str = "localhost"
    mongodb_port: int = 27017
    mongodb_user: str = ""
    mongodb_password: str = ""
    mongodb_db: str = "fastapi_db"
    mongodb_uri: str | None = None

    # Oracle
    oracle_host: str = "localhost"
    oracle_port: int = 1521
    oracle_user: str = "system"
    oracle_password: str = "oracle"
    oracle_service_name: str = "XEPDB1"
    oracle_uri: str | None = None

    # File upload
    upload_dir: str = "assets/uploads"
    upload_max_size_mb: float = 10.0
    # Comma-separated extensions (e.g. "jpg,jpeg,png,gif,pdf,doc,docx")
    upload_allowed_extensions: str = "jpg,jpeg,png,gif,webp,pdf,doc,docx,xls,xlsx,txt,csv"

    # Seed (first login) - create admin user if no users exist. Empty = skip.
    seed_admin_email: str = ""
    seed_admin_password: str = ""

    # JWT
    jwt_secret_key: str = "change-this-secret-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expiration_minutes: int = 60

    @property
    def cors_origins_list(self) -> list[str]:
        """Parse CORS origins from comma-separated string."""
        if self.cors_origins.strip() == "*":
            return ["*"]
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def allowed_hosts_list(self) -> list[str] | None:
        """Parse allowed hosts for TrustedHostMiddleware. None = disabled."""
        if not self.allowed_hosts.strip():
            return None
        return [h.strip() for h in self.allowed_hosts.split(",") if h.strip()]

    @property
    def is_production(self) -> bool:
        return self.env.lower() in ("production", "prod")

    @property
    def upload_max_bytes(self) -> int:
        return int(self.upload_max_size_mb * 1024 * 1024)

    @property
    def upload_allowed_extensions_list(self) -> set[str]:
        return {e.strip().lower() for e in self.upload_allowed_extensions.split(",") if e.strip()}

    @property
    def postgres_url(self) -> str:
        if self.postgres_uri:
            return self.postgres_uri.replace("postgresql://", "postgresql+asyncpg://", 1)
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def mongodb_url(self) -> str:
        if self.mongodb_uri:
            return self.mongodb_uri
        if self.mongodb_user and self.mongodb_password:
            return (
                f"mongodb://{self.mongodb_user}:{self.mongodb_password}"
                f"@{self.mongodb_host}:{self.mongodb_port}/{self.mongodb_db}"
            )
        return f"mongodb://{self.mongodb_host}:{self.mongodb_port}/{self.mongodb_db}"

    @property
    def oracle_url(self) -> str:
        if self.oracle_uri:
            return self.oracle_uri.replace("oracle://", "oracle+oracledb://", 1)
        return (
            f"oracle+oracledb://{self.oracle_user}:{self.oracle_password}"
            f"@{self.oracle_host}:{self.oracle_port}/?service_name={self.oracle_service_name}"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
