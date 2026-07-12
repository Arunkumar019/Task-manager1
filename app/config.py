import os
from pathlib import Path
from urllib.parse import quote_plus

from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent


def _build_default_database_url() -> str:
    db_user = os.getenv("DB_USER", "root")
    db_password = os.getenv("DB_PASSWORD", "root@123")
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = os.getenv("DB_PORT", "3306")
    db_name = os.getenv("DB_NAME", "task_knowledge_system")
    encoded_password = quote_plus(db_password)
    return f"mysql+pymysql://{db_user}:{encoded_password}@{db_host}:{db_port}/{db_name}?charset=utf8mb4"


class Settings(BaseSettings):
    app_name: str = "Task & Knowledge Management System"
    database_name: str = "task_knowledge_system"
    database_url: str = ""
    secret_key: str = "task-knowledge-jwt-secret"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    upload_dir: str = str(BASE_DIR / "uploads")
    vector_index_path: str = str(BASE_DIR / "vector_store" / "faiss.index")
    vector_metadata_path: str = str(BASE_DIR / "vector_store" / "metadata.json")

    class Config:
        env_file = BASE_DIR / ".env"
        case_sensitive = False
        extra = "ignore"


settings = Settings()
if not settings.database_url:
    settings.database_url = _build_default_database_url()
