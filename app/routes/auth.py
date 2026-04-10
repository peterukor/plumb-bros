# ============================================================
# app/routes/auth.py - Login and Logout Routes
#
# Handles plumber authentication:
#   GET  /login  -> Show the login form
#   POST /login  -> Validate credentials and start a session
#   GET  /logout -> End the session and go back to login
# ============================================================

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
)
from werkzeug.security import check_password_hash

from app.database import get_db

# A Blueprint is a group of related routes.
# "auth" is the name used when building URLs: url_for("auth.login")
blueprint = Blueprint("auth", __name__)

# Maps the transaction type the plumber selects to the correct route
TRANSACTION_ROUTE_MAP = {
    "search":   "customers.search",
    "schedule": "appointments.schedule",
    "cancel":   "appointments.cancel",
    "request":  "supplies.request_supplies",
    "update":   "customers.update",
    "create":   "customers.create",
}


@blueprint.route("/")
def index():
    """
    Redirect the root URL to the login page.
    Visiting http://localhost:5000/ takes you straight to the login form.
    """
    return redirect(url_for("auth.login"))


@blueprint.route("/login", methods=["GET", "POST"])
def login():
    """
    GET:  Show the login form.
    POST: Read the submitted form, check the credentials, and either
          redirect to the chosen transaction page or show an error.
    """
    if request.method == "GET":
        # Just show the empty login form
        return render_template("auth/login.html")

    # --- Handle POST (form submission) ---

    # Read each field from the submitted form
    first_name       = request.form.get("first_name", "").strip()
    last_name        = request.form.get("last_name", "").strip()
    password         = request.form.get("password", "")
    plumber_id       = request.form.get("plumber_id", "").strip()
    phone_number     = request.form.get("phone_number", "").strip()
    email_address    = request.form.get("email_address", "").strip()
    email_confirm    = request.form.get("email_confirm")   # checkbox: "on" or None
    transaction_type = request.form.get("transaction_type", "").strip()

    # If the "Send Email Confirmation" checkbox was checked, email is required
    if email_confirm and not email_address:
        flash("Email address is required when email confirmation is checked.", "danger")
        return render_template("auth/login.html")

    # Look up the plumber in the database by the fields they entered.
    # We match on everything except the password so we can do a safe
    # hash comparison below.
    db = get_db()
    plumber = db.execute(
        """
        SELECT plumber_id, first_name, last_name, password_hash,
               phone_number, email_address
        FROM plumbers
        WHERE first_name    = ?
          AND last_name     = ?
          AND plumber_id    = ?
          AND phone_number  = ?
        """,
        (first_name, last_name, plumber_id, phone_number),
    ).fetchone()

    # If no record was found, the credentials are wrong
    if plumber is None:
        flash("Invalid credentials. Please check your details and try again.", "danger")
        return render_template("auth/login.html")

    # check_password_hash compares the entered password against the stored hash.
    # It returns True if they match, False otherwise.
    password_is_correct = check_password_hash(plumber["password_hash"], password)

    if not password_is_correct:
        flash("Invalid credentials. Please check your details and try again.", "danger")
        return render_template("auth/login.html")

    # If email confirmation was requested, verify the email matches the record
    if email_confirm and email_address and plumber["email_address"] != email_address:
        flash("The email address does not match our records.", "danger")
        return render_template("auth/login.html")

    # --- Credentials are valid: store plumber info in the session ---
    # The session is a secure cookie. The data stored here is available
    # on every subsequent request until the plumber logs out.
    session.clear()
    session["plumber_id"]   = plumber["plumber_id"]
    session["plumber_name"] = plumber["first_name"] + " " + plumber["last_name"]

    # Redirect to the page the plumber selected in the transaction dropdown
    destination_route = TRANSACTION_ROUTE_MAP.get(transaction_type)

    if destination_route is None:
        flash("Please select a valid transaction type.", "warning")
        return render_template("auth/login.html")

    return redirect(url_for(destination_route))


@blueprint.route("/logout")
def logout():
    """
    End the plumber's session and send them back to the login page.
    session.clear() removes all data stored in the session cookie.
    """
    session.clear()
    flash("You have been logged out successfully.", "success")
    return redirect(url_for("auth.login"))
