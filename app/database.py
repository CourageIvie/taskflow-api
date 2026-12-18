"""Database connection setup.

The connection string comes from the DATABASE_URL environment variable,
so the same code runs against SQLite on your laptop and PostgreSQL in
Docker, Kubernetes or the cloud. This is "configuration through the
environment" (factor III of the Twelve-Factor App).
"""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./taskflow.db")

# SQLite needs this flag when used from multiple threads; Postgres does not.
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

# pool_pre_ping checks a connection is alive before using it, which avoids
# errors after the database restarts.
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    """Give each request its own database session and always close it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
