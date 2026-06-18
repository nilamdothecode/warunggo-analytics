"""
Database setup.

We use SQLAlchemy as the ORM. By default this runs on SQLite (a single
file, zero setup) so you can clone and run immediately. To switch to
PostgreSQL later, just change DATABASE_URL in your .env file — nothing
else in the code needs to change.

    SQLite     -> sqlite:///./warungo.db
    PostgreSQL -> postgresql+psycopg://user:pass@localhost:5432/warungo
"""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Read the connection string from the environment, fall back to SQLite.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./warungo.db")

# `check_same_thread` is a SQLite-only quirk; ignore it for other databases.
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)

# A session factory. We create one session per request (see get_db below).
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# All ORM models inherit from this Base.
Base = declarative_base()


def get_db():
    """
    FastAPI dependency that hands a database session to a route, then
    always closes it afterwards — even if the route raises an error.

    Usage in a route:
        def my_route(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
