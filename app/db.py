"""Database connection. The only place that knows which database is in use."""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Read from the environment so the same code runs against any database.
# With nothing set, use a local SQLite file.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./claimtrack.db")

# The engine manages connections to the database.
engine = create_engine(DATABASE_URL)

# Calling SessionLocal() opens a session: one conversation with the database.
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    """Parent class for all database tables."""


def get_db():
    """Give each request its own session and always close it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
