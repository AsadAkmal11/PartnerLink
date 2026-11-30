import os
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# The backend folder, so .env and the SQLite file resolve the same way no matter
# which directory the server is started from.
BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    port: int = 4000
    node_env: str = "development"
    allowed_origins: str = "http://localhost:5173"
    database_url: str = "sqlite:///./data/partnerlink.db"
    jwt_secret: str = "partnerlink-dev-secret-change-me"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 24 * 7
    giki_email_domain: str = "giki.edu.pk"
    # Admin account created on first start. Locally it defaults to admin123; on a hosted
    # deployment there is no default, so no admin exists until ADMIN_PASSWORD is set.
    admin_email: str = "admin@giki.edu.pk"
    admin_password: str | None = None

    @property
    def hosted(self) -> bool:
        """True on Vercel (serverless, read-only disk, public URL)."""
        return bool(os.getenv("VERCEL"))

    @property
    def seed_admin_password(self) -> str | None:
        if self.admin_password:
            return self.admin_password
        return None if self.hosted else "admin123"

    @property
    def resolved_database_url(self) -> str:
        """Normalise the database URL.

        Postgres URLs from hosting providers (postgres:// or postgresql://) use the psycopg 3
        driver. Relative SQLite paths (sqlite:///./data/x.db) are anchored to the backend
        folder, or to /tmp on a hosted deployment, whose disk is read-only.
        """
        url = self.database_url
        for scheme in ("postgres://", "postgresql://"):
            if url.startswith(scheme):
                return "postgresql+psycopg://" + url[len(scheme):]
        prefix = "sqlite:///./"
        if url.startswith(prefix) and self.hosted:
            return "sqlite:////tmp/" + Path(url[len(prefix):]).name
        if self.database_url.startswith(prefix):
            path = BACKEND_DIR / self.database_url[len(prefix):]
            path.parent.mkdir(parents=True, exist_ok=True)
            return "sqlite:///" + path.as_posix()
        return self.database_url

    @property
    def origins(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
