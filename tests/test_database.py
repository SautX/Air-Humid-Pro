
import pytest

from sqlalchemy import inspect

from backend.database.database import (
    engine,
    init_db,
    test_connection,
    Base,
)


def test_database_initialization():
    init_db()

    assert engine is not None


def test_database_connection():
    init_db()

    assert test_connection() is True


def test_database_tables_created():
    init_db()

    inspector = inspect(engine)
    tables = inspector.get_table_names()

    expected_tables = {
        "sensor_readings",
        "devices",
        "locations",
        "users",
        "notifications",
    }

    assert expected_tables.issubset(set(tables))


def test_database_metadata():
    init_db()

    assert len(Base.metadata.tables) >= 5
