"""
shared/core/config.py

Central settings module consumed by every service.
Each service imports what it needs; unused settings are simply ignored.
Pydantic-settings validates and type-coerces every value at startup.
"""

from functools import lru_cache
from typing import List

from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",  # silently ignore unknown env vars
    )

    # ── Application ──────────────────────────────────────────
    app_env: str = "development"
    app_debug: bool = True
    app_secret_key: str = "change-me"

    # ── JWT ──────────────────────────────────────────────────
    jwt_secret_key: str = "jwt-secret"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 30
    jwt_refresh_token_expire_days: int = 7

    # ── PostgreSQL ───────────────────────────────────────────
    database_url: str = "postgresql+asyncpg://convosphere:convosphere_pass@localhost:5432/convosphere_auth"

    # ── MongoDB ──────────────────────────────────────────────
    mongo_uri: str = "mongodb://localhost:27017/convosphere_messages"
    mongo_db: str = "convosphere_messages"

    # ── Redis ────────────────────────────────────────────────
    redis_uri: str = "redis://localhost:6379/0"

    # ── Kafka ────────────────────────────────────────────────
    kafka_bootstrap_servers: str = "localhost:9092"
    kafka_consumer_group_id: str = "convosphere-consumers"

    kafka_topic_messages: str = "convosphere.messages"
    kafka_topic_notifications: str = "convosphere.notifications"
    kafka_topic_ai_events: str = "convosphere.ai.events"
    kafka_topic_analytics: str = "convosphere.analytics"

    # ── Object Storage ───────────────────────────────────────
    s3_endpoint_url: str = "http://localhost:9000"
    s3_access_key: str = "minioadmin"
    s3_secret_key: str = "minioadmin"
    s3_bucket_media: str = "convosphere-media"
    s3_region: str = "us-east-1"
    s3_presigned_url_expiry: int = 3600

    # ── CORS ─────────────────────────────────────────────────
    cors_origins: List[str] = ["http://localhost:3000"]

    # ── Service ports ────────────────────────────────────────
    auth_service_port: int = 8001
    messaging_service_port: int = 8002
    media_service_port: int = 8003
    call_signaling_service_port: int = 8004
    ai_service_port: int = 8005
    notification_service_port: int = 8006
    analytics_service_port: int = 8007

    # ── WebRTC ───────────────────────────────────────────────
    turn_server_url: str = "turn:localhost:3478"
    turn_username: str = "convosphere"
    turn_credential: str = "turnpassword"
    stun_server_url: str = "stun:stun.l.google.com:19302"

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: object) -> List[str]:
        """Allow CORS_ORIGINS as JSON list string or comma-separated."""
        if isinstance(v, str):
            import json
            try:
                return json.loads(v)
            except ValueError:
                return [origin.strip() for origin in v.split(",")]
        return v  # type: ignore[return-value]

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def kafka_servers_list(self) -> List[str]:
        return [s.strip() for s in self.kafka_bootstrap_servers.split(",")]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached Settings singleton. Import this function, not Settings."""
    return Settings()
