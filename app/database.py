import re

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.engine.url import make_url
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import settings


print("=" * 80)
print("DATABASE URL:", settings.database_url)
print("=" * 80)


def _sanitize_database_name(name: str) -> str:
    normalized = re.sub(r"[^A-Za-z0-9_]", "_", name or "task_knowledge_system").strip("_")
    return normalized or "task_knowledge_system"


def _ensure_database_exists():
    if not settings.database_url.startswith("mysql"):
        return

    try:
        url_obj = make_url(settings.database_url)
        database_name = _sanitize_database_name(
            url_obj.database or settings.database_name
        )

        admin_url = URL.create(
            drivername=url_obj.drivername,
            username=url_obj.username,
            password=url_obj.password,
            host=url_obj.host,
            port=url_obj.port,
            database=None,
            query=url_obj.query,
        )

        admin_engine = create_engine(admin_url, pool_pre_ping=True)

        with admin_engine.connect() as conn:
            conn.execute(
                text(f"CREATE DATABASE IF NOT EXISTS `{database_name}`")
            )
            conn.commit()

            print(f"Database '{database_name}' verified.")

    except Exception as e:
        print("\n")
        print("=" * 80)
        print("DATABASE CONNECTION ERROR")
        print(e)
        print("=" * 80)
        raise


_ensure_database_exists()

engine = create_engine(
    settings.database_url,
    connect_args={
        "check_same_thread": False
    } if settings.database_url.startswith("sqlite") else {},
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()