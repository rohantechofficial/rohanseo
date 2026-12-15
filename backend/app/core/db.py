from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from .config import settings

def _normalise_database_url(url: str) -> str:
    """Render/Railway/Fly hand out postgres:// or plain postgresql:// URLs,
    but this project uses psycopg (v3), which SQLAlchemy reaches as
    postgresql+psycopg://. Normalise so free-host deploys work without
    the user hand-editing the URL. SQLite and explicit driver URLs pass
    through unchanged."""
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://"):]
    return url

DATABASE_URL = _normalise_database_url(settings.database_url)
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()
def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()
