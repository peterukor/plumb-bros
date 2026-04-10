# ============================================================
# app/__init__.py - Application Factory
#
# This file creates and configures the Flask app.
# Using a factory function (create_app) instead of creating
# the app directly makes it easy to create multiple versions
# of the app — one for development, one for testing, etc.
# ============================================================

import os
from flask import Flask
from flask_wtf.csrf import CSRFProtect
from dotenv import load_dotenv

# CSRFProtect is initialized here but not attached to an app yet.
# It gets attached inside create_app() via csrf.init_app(app).
csrf = CSRFProtect()


def create_app(test_config=None):
    """
    Create and configure the Flask application.

    Parameters:
        test_config (dict, optional): A dictionary of config values that
            override the defaults. Used by the test suite so tests can
            run with a separate database and CSRF disabled.

    Returns:
        A configured Flask application object.
    """

    # Load environment variables from the .env file (if it exists)
    load_dotenv()

    # Create the Flask app.
    # __name__ tells Flask where to look for templates and static files.
    # instance_relative_config=True means Flask will look for config files
    # inside the 'instance/' folder (which is gitignored — safe for secrets).
    app = Flask(__name__, instance_relative_config=True)

    # --- Default Configuration ---
    app.config.from_mapping(
        # SECRET_KEY signs the session cookie so users can't tamper with it.
        # In development it falls back to a placeholder, but in production
        # you MUST set a real secret in the .env file.
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-change-this-before-deploying"),

        # Path to the SQLite database file inside the instance/ folder
        DATABASE=os.path.join(app.instance_path, "plumb_bros.db"),

        # Whether Flask shows detailed error pages (turn off in production)
        DEBUG=os.environ.get("DEBUG", "True") == "True",

        # Enable CSRF protection globally on all forms
        WTF_CSRF_ENABLED=True,
    )

    # If test_config is provided (e.g., from the test suite), override the defaults
    if test_config is not None:
        app.config.update(test_config)

    # Make sure the instance/ folder exists so the database file can be created
    os.makedirs(app.instance_path, exist_ok=True)

    # --- Initialize Extensions ---
    csrf.init_app(app)

    # --- Initialize Database ---
    from . import database
    database.init_app(app)

    # --- Register Blueprints (Route Groups) ---
    # Each blueprint is a group of related routes defined in its own file
    from .routes import auth, customers, appointments, supplies
    app.register_blueprint(auth.blueprint)
    app.register_blueprint(customers.blueprint)
    app.register_blueprint(appointments.blueprint)
    app.register_blueprint(supplies.blueprint)

    return app
