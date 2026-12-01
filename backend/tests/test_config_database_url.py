from sqlalchemy.engine import make_url

from app.core.config import Settings


def test_password_with_reserved_characters_is_escaped():
    s = Settings(POSTGRES_HOST="postgres", POSTGRES_PASSWORD="p@ss:w/rd#1")
    url = make_url(s.DATABASE_URL)
    assert url.password == "p@ss:w/rd#1"
    assert url.host == "postgres"
    assert url.username == "lifeharness"
    assert url.database == "lifeharness"


def test_explicit_database_url_wins():
    s = Settings(DATABASE_URL="sqlite:///./x.db", POSTGRES_HOST="postgres", POSTGRES_PASSWORD="x")
    assert s.DATABASE_URL == "sqlite:///./x.db"


def test_default_stays_sqlite_without_postgres_host():
    s = Settings()
    assert s.DATABASE_URL.startswith("sqlite") or "DATABASE_URL" in s.model_fields_set
