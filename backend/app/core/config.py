from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


# backend/
BASE_DIR = Path(__file__).resolve().parents[2]

# backend/.env
ENV_FILE = BASE_DIR / ".env"

DEFAULT_CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5174",
    "https://trip-ai-nu.vercel.app",
    "https://ghumanteyy.vercel.app",
]


class Settings(BaseSettings):

    DATABASE_URL: str

    SECRET_KEY: str

    ALGORITHM: str = "HS256"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    ENVIRONMENT: str = "development"

    LOG_LEVEL: str = "INFO"

    SQL_ECHO: bool = False

    CORS_ORIGINS: str = ""

    AI_SERVICE_URL: str = ""

    AI_SERVICE_TOKEN: str = ""

    # Image storage (Cloudinary for now; storage service is provider-agnostic)
    CLOUDINARY_CLOUD_NAME: str = ""

    CLOUDINARY_API_KEY: str = ""

    CLOUDINARY_API_SECRET: str = ""

    CLOUDINARY_FOLDER: str = "ghumantey/homestays"

    MAX_IMAGE_UPLOAD_MB: int = 5

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cloudinary_configured(self) -> bool:
        return bool(
            self.CLOUDINARY_CLOUD_NAME.strip()
            and self.CLOUDINARY_API_KEY.strip()
            and self.CLOUDINARY_API_SECRET.strip()
        )

    @property
    def max_image_upload_bytes(self) -> int:
        return self.MAX_IMAGE_UPLOAD_MB * 1024 * 1024

    @property
    def cors_origins(self) -> list[str]:
        raw = self.CORS_ORIGINS.strip()

        if not raw:
            return DEFAULT_CORS_ORIGINS

        return [
            origin.strip().rstrip("/")
            for origin in raw.split(",")
            if origin.strip()
        ]


settings = Settings()


# Compatibility for old imports

DATABASE_URL = settings.DATABASE_URL

SECRET_KEY = settings.SECRET_KEY

ALGORITHM = settings.ALGORITHM

ACCESS_TOKEN_EXPIRE_MINUTES = (
    settings.ACCESS_TOKEN_EXPIRE_MINUTES
)
