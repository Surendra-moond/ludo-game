from functools import lru_cache
from decimal import Decimal
from typing import Literal

from pydantic import AnyHttpUrl, Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
    app_name: str = "Ludo Game API"
    environment: Literal["development", "test", "staging", "production"] = "development"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"
    database_url: str
    secret_key: SecretStr = Field(min_length=32)
    access_token_expire_minutes: int = Field(default=60, ge=1, le=1440)
    refresh_token_expire_minutes: int = Field(default=1440, ge=1, le=43200)
    otp_code_expire_minutes: int = Field(default=5, ge=1, le=60)
    otp_max_requests_per_hour: int = Field(default=3, ge=1, le=20)
    cors_origins: list[AnyHttpUrl] = []
    rate_limit: str = "60/minute"
    log_level: str = "INFO"
    minimum_deposit_amount: Decimal = Field(default=Decimal("10.00"), gt=0, max_digits=18, decimal_places=2)
    razorpay_key_id: str | None = None
    razorpay_key_secret: SecretStr | None = None
    razorpay_webhook_secret: SecretStr | None = None

    @field_validator("cors_origins", mode="before")
    @classmethod
    def normalize_cors_origins(cls, value: object) -> object:
        if isinstance(value, str) and not value.startswith("["):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
