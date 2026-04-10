# ============================================================
# app/decorators.py - Custom Route Decorators
#
# A decorator is a function that wraps another function to add
# extra behavior. Python uses the @ symbol for decorators.
#
# Example usage:
#   @login_required
#   def some_route():
#       ...
#
# If the plumber is not logged in, they get redirected to
# the login page instead of seeing the protected content.
# ============================================================

from functools import wraps
from flask import session, redirect, url_for, flash


def login_required(view_function):
    """
    Decorator that protects a route from unauthenticated access.

    How it works:
        1. The decorated view function gets wrapped in a new function.
        2. When a request comes in, the wrapper runs first.
        3. It checks if 'plumber_id' is in the session (set during login).
        4. If yes: the original view runs normally.
        5. If no: the user gets a flash message and is sent to the login page.

    Parameters:
        view_function: The route function being decorated.

    Returns:
        The wrapped function.
    """

    # @wraps(view_function) preserves the original function's name and
    # docstring, which matters for Flask's URL routing system
    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        # Check if a plumber_id was stored in the session during login
        if "plumber_id" not in session:
            flash("Please log in to access that page.", "warning")
            return redirect(url_for("auth.login"))

        # The plumber is logged in — proceed to the original route
        return view_function(*args, **kwargs)

    return wrapped_view
