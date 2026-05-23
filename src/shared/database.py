from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import scoped_session, sessionmaker

_engine: Engine | None = None
_session_factory = scoped_session(
    sessionmaker(autoflush=False, autocommit=False, expire_on_commit=False)
)


def init_db(database_url: str, echo: bool = False) -> Engine:
    global _engine

    connect_args = {"check_same_thread": False} if database_url.startswith("sqlite") else {}
    _engine = create_engine(
        database_url,
        echo=echo,
        future=True,
        pool_pre_ping=True,
        connect_args=connect_args,
    )
    _session_factory.remove()
    _session_factory.configure(bind=_engine)
    return _engine


def get_session():
    if _engine is None:
        raise RuntimeError("Database engine is not initialized.")
    return _session_factory()


def remove_session() -> None:
    _session_factory.remove()


def create_all() -> None:
    if _engine is None:
        raise RuntimeError("Database engine is not initialized.")
    from src.shared.models import Base

    Base.metadata.create_all(bind=_engine)


def drop_all() -> None:
    if _engine is None:
        raise RuntimeError("Database engine is not initialized.")
    from src.shared.models import Base

    Base.metadata.drop_all(bind=_engine)
