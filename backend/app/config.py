from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "FinSight API"
    database_url: str = "postgresql://finsight_user:finsight_pass@localhost/finsight_db"
    upload_dir: str = "uploads"
    max_upload_size: int = 50 * 1024 * 1024  # 50MB

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings():
    return Settings()
