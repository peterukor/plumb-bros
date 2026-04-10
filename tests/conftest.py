# ============================================================
# tests/conftest.py - Shared Test Setup (Fixtures)
#
# pytest automatically reads this file before running any tests.
# The "fixtures" here (functions decorated with @pytest.fixture)
# are shared helpers that every test file can use.
#
# Key fixtures defined here:
#   app     -> A configured Flask app using a temporary test database
#   client  -> A test client that can send fake HTTP requests
#   db      -> A direct connection to the test database (for seeding data)
# ============================================================

import os
import tempfile
import pytest
from werkzeug.security import generate_password_hash

from app import create_app
from app.database import init_db, get_db


@pytest.fixture
def app():
    """
    Create a test version of the Flask app.

    Uses a real SQLite file in a temporary location instead of the normal
    instance/ folder. This keeps test data completely separate from your
    development database.

    The TESTING flag tells Flask to propagate exceptions instead of
    returning 500 error pages, which makes test failures easier to debug.
    WTF_CSRF_ENABLED is turned off so tests don't need to include CSRF tokens.
    """
    # Create a temporary file to act as the test database
    db_file_descriptor, db_path = tempfile.mkstemp()

    test_app = create_app({
        "TESTING":          True,
        "DATABASE":         db_path,
        "WTF_CSRF_ENABLED": False,           # CSRF is already tested at the browser level
        "SECRET_KEY":       "test-secret",
    })

    # Initialize the database tables and insert test data
    with test_app.app_context():
        init_db()
        _seed_test_data(get_db())

    yield test_app

    # Clean up the temporary database file after the tests finish
    os.close(db_file_descriptor)
    os.unlink(db_path)


@pytest.fixture
def client(app):
    """
    Return a test client for sending HTTP requests in tests.
    Use this like: client.get("/login") or client.post("/login", data={...})
    """
    return app.test_client()


@pytest.fixture
def auth_client(client):
    """
    Return a test client that is already logged in as the test plumber.
    Use this for testing routes that require authentication.
    """
    # Set the session directly so we don't have to go through the login form
    with client.session_transaction() as session:
        session["plumber_id"]   = "1234"
        session["plumber_name"] = "Test Plumber"
    return client


@pytest.fixture
def db(app):
    """
    Return a direct database connection for reading/writing in tests.
    Useful when you need to check that something was actually saved.
    """
    with app.app_context():
        yield get_db()


# ----------------------------------------------------------
# Internal helper — not a fixture, just a regular function
# ----------------------------------------------------------

def _seed_test_data(database):
    """
    Insert sample data into the test database.
    Called once when the test app is created.

    This creates:
      - One test plumber (ID: 1234, Password: Admin@1)
      - One test customer (ID: 5678)
    """
    database.execute(
        """
        INSERT INTO plumbers
            (plumber_id, first_name, last_name, password_hash, phone_number, email_address)
        VALUES
            (?, ?, ?, ?, ?, ?)
        """,
        (
            "1234",
            "Test",
            "Plumber",
            generate_password_hash("Admin@1"),
            "555-123-4567",
            "test@plumbbros.com",
        ),
    )

    database.execute(
        """
        INSERT INTO customers
            (customer_id, first_name, last_name, street_address,
             city, state, zip_code, phone_number)
        VALUES
            (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        ("5678", "Jane", "Smith", "99 Oak Ave", "Newark", "NJ", "07102", "555-987-6543"),
    )

    database.commit()
