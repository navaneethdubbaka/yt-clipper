from pydantic_settings import BaseSettings
from pydantic import AnyUrl

class Settings(BaseSettings):
    # General
    APP_NAME: str = "YouTube Clipper API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Limits
    MAX_DURATION_SECONDS: int = 3 * 3600  # 3 hours

    # Storage
    STORAGE_BASE: str = "app/storage"
    TMP_DIR: str = "app/storage/tmp"
    OUTPUT_DIR: str = "app/storage/output"

    # Security / Ops
    REQUIRE_API_KEY: bool = False
    API_KEY_HEADER: str = "x-api-key"
    API_KEY_VALUE: str | None = None

    # CORS
    CORS_ALLOW_ALL: bool = True
    CORS_ALLOW_ORIGINS: list[str] = ["*"]
    CORS_ALLOW_METHODS: list[str] = ["*"]
    CORS_ALLOW_HEADERS: list[str] = ["*"]

    # Timeouts
    PRECISE_MULTIPLIER: float = 8.0
    FAST_MULTIPLIER: float = 3.0
    MIN_TIMEOUT: int = 60  # seconds

    class Config:
        env_file = ".env"

settings = Settings()
