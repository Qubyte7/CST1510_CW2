"""
tests/test_records.py
Unit tests for database CRUD operations in app_model/records.py
"""

import sqlite3
import pytest

from app_model.records import (
    add_record,
    count_records,
    delete_record,
    get_all_records,
    get_columns,
    search_records,
    update_record,
)


@pytest.fixture
def db_conn():
    """Create a temporary in-memory database with a sample records table for each test."""
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE records (
            id TEXT,
            mag REAL,
            time INTEGER,
            location TEXT
        )
    """)
    conn.commit()

    yield conn

    conn.close()


def test_add_and_count_records(db_conn):
    """Test inserting a row and verifying total count."""
    assert count_records(db_conn) == 0

    sample = {
        "id": "eq_1",
        "mag": 4.5,
        "time": 1712345678000,
        "location": "Southern California",
    }
    add_record(db_conn, sample)

    assert count_records(db_conn) == 1


def test_update_record(db_conn):
    """Test updating a specific column for an existing record."""
    sample = {
        "id": "eq_1",
        "mag": 4.5,
        "time": 1712345678000,
        "location": "Southern California",
    }
    add_record(db_conn, sample)

    # In SQLite, the first inserted row has row_id = 1
    rows_changed = update_record(db_conn, row_id=1, column="mag", value=5.8)
    assert rows_changed == 1

    # Verify that the value actually changed in the table
    df = get_all_records(db_conn)
    assert df.loc[0, "mag"] == 5.8


def test_delete_record(db_conn):
    """Test deleting a row by its row_id."""
    sample = {
        "id": "eq_1",
        "mag": 4.5,
        "time": 1712345678000,
        "location": "Southern California",
    }
    add_record(db_conn, sample)
    assert count_records(db_conn) == 1

    deleted_count = delete_record(db_conn, row_id=1)
    assert deleted_count == 1
    assert count_records(db_conn) == 0


def test_search_records(db_conn):
    """Test searching records by text in a specific column."""
    add_record(db_conn, {"id": "eq_1", "mag": 3.2, "time": 100, "location": "Alaska"})
    add_record(db_conn, {"id": "eq_2", "mag": 6.1, "time": 200, "location": "Japan Region"})

    results = search_records(db_conn, column="location", text="Japan")
    assert len(results) == 1
    assert results.iloc[0]["id"] == "eq_2"


def test_invalid_column_raises_error(db_conn):
    """Test that querying a non-existent column safely raises a ValueError."""
    with pytest.raises(ValueError):
        search_records(db_conn, column="fake_column", text="test")