from collections.abc import Iterator
from contextlib import contextmanager
from urllib.parse import urlparse, urlunparse

from dotenv import dotenv_values
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker


def database_url_from_env(env_file: str = ".env") -> str:
    values = dotenv_values(env_file)
    url = values.get("DATABASE_URL") or ""
    if not url:
        msg = "DATABASE_URL is required for CockroachDB persistence checks"
        raise RuntimeError(msg)
    return url


def make_sqlalchemy_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme == "postgresql":
        return urlunparse(parsed._replace(scheme="cockroachdb+psycopg"))
    if parsed.scheme == "postgres":
        return urlunparse(parsed._replace(scheme="cockroachdb+psycopg"))
    return url


def create_engine_from_env(env_file: str = ".env", *, echo: bool = False) -> Engine:
    return create_engine(make_sqlalchemy_url(database_url_from_env(env_file)), echo=echo)


def session_factory_from_env(env_file: str = ".env") -> sessionmaker[Session]:
    return sessionmaker(bind=create_engine_from_env(env_file), expire_on_commit=False)


@contextmanager
def session_scope(session_factory: sessionmaker[Session]) -> Iterator[Session]:
    session = session_factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
