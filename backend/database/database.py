
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from backend.config import settings


# ---------------------------------------
# DATABASE CONFIGURATION
# ---------------------------------------

DATABASE_URL = settings.DATABASE_URL

# Ensure local database directory exists.
if DATABASE_URL.startswith("sqlite:///"):

    database_path = DATABASE_URL.replace(
        "sqlite:///",
        "",
        1
    )

    Path(database_path).parent.mkdir(
        parents=True,
        exist_ok=True
    )


# ---------------------------------------
# DATABASE ENGINE
# ---------------------------------------

connect_args = {}

if DATABASE_URL.startswith("sqlite"):

    connect_args = {
        "check_same_thread": False
    }


engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True
)


# ---------------------------------------
# SESSION FACTORY
# ---------------------------------------

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# ---------------------------------------
# DECLARATIVE BASE
# ---------------------------------------

Base = declarative_base()


# ---------------------------------------
# DATABASE SESSION
# ---------------------------------------

def get_db():

    db = SessionLocal()

    try:

        yield db

    finally:

        db.close()


# ---------------------------------------
# CREATE DATABASE TABLES
# ---------------------------------------

def init_db():

    from backend.database import models

    Base.metadata.create_all(
        bind=engine
    )

    print("Air Humid Pro database initialized.")


# ---------------------------------------
# DATABASE CONNECTION TEST
# ---------------------------------------

def test_connection():

    try:

        with engine.connect() as connection:

            connection.exec_driver_sql(
                "SELECT 1"
            )

        return True

    except Exception as error:

        print("Database connection error:", error)

        return False
