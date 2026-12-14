import os
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

engine = create_engine(
    os.environ.get(
        "DATABASE_URL",
        "postgresql+psycopg://covenant@db:5432/covenant_monitor",
    ),
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(bind=engine)


def get_db() -> Iterator[Session]:
    with SessionLocal() as db:
        yield db