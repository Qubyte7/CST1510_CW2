"""
tests/test_auth.py
Unit tests for password hashing, user registration, and login verification.
"""

import sqlite3
import pytest

from app_model.schema import create_user_table
from app_model.users import (
    generate_hash,
    get_user,
    is_valid_hash,
    login_user,
    register_user,
    update_password,
)


@pytest.fixture
def auth_db():
    """Create an in-memory SQLite database with the full users table schema."""
    conn = sqlite3.connect(":memory:")
    create_user_table(conn)  # builds the users table with all columns
    yield conn
    conn.close()


def test_password_hashing():
    """Verify bcrypt creates valid hashes and does not store plain text."""
    plain = "SuperSecret123!"
    hashed = generate_hash(plain)

    # Hash should be a bcrypt string, not equal to plain text
    assert hashed != plain
    assert is_valid_hash(plain, hashed) is True
    assert is_valid_hash("WrongPassword", hashed) is False


def test_register_user_success(auth_db):
    """Verify that a valid user can register."""
    ok, message = register_user(auth_db, "alice", "Password123!")
    assert ok is True

    # User should exist in the database with their TOTP secret
    user = get_user(auth_db, "alice")
    assert user is not None
    assert user[1].lower() == "alice"
    assert user[4] is not None  # totp_secret exists


def test_register_duplicate_username_fails(auth_db):
    """Verify that duplicate usernames are rejected."""
    ok1, _ = register_user(auth_db, "alice", "Password123!")
    assert ok1 is True

    # Same username should fail due to UNIQUE constraint
    ok2, message = register_user(auth_db, "alice", "AnotherPassword123!")
    assert ok2 is False
    assert "already taken" in message.lower()


def test_register_short_password_fails(auth_db):
    """Verify that passwords shorter than 8 characters are rejected."""
    ok, message = register_user(auth_db, "bob", "short")
    assert ok is False
    assert "8 characters" in message


def test_login_user(auth_db):
    """Verify login succeeds with right password and fails with wrong one."""
    register_user(auth_db, "charlie", "CorrectPassword123!")

    # Correct credentials
    ok, _ = login_user(auth_db, "charlie", "CorrectPassword123!")
    assert ok is True

    # Incorrect password
    ok, message = login_user(auth_db, "charlie", "WrongPassword!")
    assert ok is False
    assert "Wrong username or password" in message

    # Non-existent username
    ok, _ = login_user(auth_db, "nobody", "SomePassword123!")
    assert ok is False


def test_update_password(auth_db):
    """Verify that updating a user's password takes effect immediately."""
    register_user(auth_db, "dana", "OldPassword123!")

    # Verify old password works
    ok, _ = login_user(auth_db, "dana", "OldPassword123!")
    assert ok is True

    # Update password
    update_password(auth_db, "dana", "NewPassword456!")

    # Old password must now fail
    ok_old, _ = login_user(auth_db, "dana", "OldPassword123!")
    assert ok_old is False

    # New password must now succeed
    ok_new, _ = login_user(auth_db, "dana", "NewPassword456!")
    assert ok_new is True