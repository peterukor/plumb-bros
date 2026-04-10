# ============================================================
# app/database.py - Database Connection and Initialization
#
# SQLite is used as the database. It stores everything in a
# single file (instance/plumb_bros.db), so there's no need
# to install or run a separate database server.
#
# Flask uses a request context (g) to hold the database
# connection. This means a new connection is opened at the
# start of each request and closed when the request finishes.
# ============================================================

import sqlite3
import click
from flask import current_app, g
from werkzeug.security import generate_password_hash


def get_db():
    """
    Get the database connection for the current request.

    If a connection doesn't exist yet for this request,
    it creates one and stores it in Flask's 'g' object.
    'g' is a temporary storage that lives for exactly one
    request, then gets cleaned up automatically.

    Returns:
        sqlite3.Connection: An open database connection.
    """
    if "db" not in g:
        g.db = sqlite3.connect(
            current_app.config["DATABASE"],
            # detect_types lets SQLite automatically convert
            # stored dates back to Python date objects
            detect_types=sqlite3.PARSE_DECLTYPES,
        )
        # Row factory makes query results behave like dictionaries.
        # Instead of result[0], you can write result["first_name"].
        g.db.row_factory = sqlite3.Row

    return g.db


def close_db(error=None):
    """
    Close the database connection at the end of the request.

    Flask calls this automatically after every request
    because we register it with app.teardown_appcontext().

    Parameters:
        error: Any exception that caused the request to fail.
            We don't use it here, but Flask passes it in.
    """
    db = g.pop("db", None)

    if db is not None:
        db.close()


def init_db():
    """
    Set up the database tables by running schema.sql.

    This reads the SQL file that defines all the tables
    and executes it. Safe to run multiple times because
    the schema uses 'CREATE TABLE IF NOT EXISTS'.
    """
    db = get_db()

    # open_resource() finds files relative to the app package folder
    with current_app.open_resource("schema.sql") as schema_file:
        db.executescript(schema_file.read().decode("utf-8"))


def seed_db():
    """
    Insert a sample plumber account so you can log in immediately.

    This is only meant for development and testing.
    The password is hashed before storing — never stored as plaintext.

    Sample login credentials:
        First Name:  Test
        Last Name:   Plumber
        Plumber ID:  1234
        Password:    Admin@1   (satisfies: uppercase, number, special char, max 5 chars)
        Phone:       555-123-4567
    """
    db = get_db()

    # Check if a sample plumber already exists to avoid duplicates
    existing = db.execute(
        "SELECT plumber_id FROM plumbers WHERE plumber_id = ?", ("1234",)
    ).fetchone()

    if existing is None:
        db.execute(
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
        db.commit()
        click.echo("Sample plumber created (ID: 1234, Password: Admin@1)")
    else:
        click.echo("Sample plumber already exists — nothing inserted.")


@click.command("init-db")
def init_db_command():
    """
    Flask CLI command to initialize the database.

    Usage:
        flask init-db

    This creates all the tables defined in schema.sql.
    Run this once when setting up the project for the first time.
    """
    init_db()
    click.echo("Database tables created successfully.")


@click.command("seed-db")
def seed_db_command():
    """
    Flask CLI command to insert sample data for development.

    Usage:
        flask seed-db

    Creates a test plumber account you can use to log in.
    """
    seed_db()


def init_app(app):
    """
    Register database functions with the Flask app.

    This is called from create_app() in __init__.py.
    It wires up the close_db function so Flask automatically
    closes the database at the end of every request,
    and registers the CLI commands.

    Parameters:
        app: The Flask application object.
    """
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
    app.cli.add_command(seed_db_command)
