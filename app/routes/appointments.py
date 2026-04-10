# ============================================================
# app/routes/appointments.py - Appointment Routes
#
# All routes here require the plumber to be logged in.
#
# Scheduling flow (two steps):
#   GET  /appointments/schedule              -> Show customer verification form
#   POST /appointments/schedule/verify       -> Check if customer exists (returns JSON)
#   GET  /appointments/book/<customer_id>    -> Show booking form
#   POST /appointments/book/<customer_id>    -> Create appointment (returns JSON)
#
# Cancellation flow:
#   GET    /appointments/cancel         -> Show cancel form
#   POST   /appointments/cancel/lookup  -> Find appointment by ID (returns JSON)
#   DELETE /appointments/cancel         -> Delete appointment and its supplies
# ============================================================

from flask import Blueprint, render_template, request, jsonify, session
from datetime import date
from app.database import get_db
from app.decorators import login_required

blueprint = Blueprint("appointments", __name__, url_prefix="/appointments")


# -------------------------------------------------------
# Scheduling: Step 1 — Verify the customer exists
# -------------------------------------------------------

@blueprint.route("/schedule", methods=["GET"])
@login_required
def schedule():
    """
    Show the customer verification form.
    The plumber enters the customer's name and ID to confirm they exist.
    """
    return render_template("appointments/schedule.html")


@blueprint.route("/schedule/verify", methods=["POST"])
@login_required
def verify_customer():
    """
    Check if a customer exists and that their name matches their ID.
    Called via AJAX from the schedule page.

    Possible responses:
        {"status": "match",     "customer_id": "..."}  -> Found, names match
        {"status": "mismatch"}                         -> ID found, names don't match
        {"status": "not_found"}                        -> No customer with that ID
    """
    first_name  = request.form.get("first_name", "").strip()
    last_name   = request.form.get("last_name", "").strip()
    customer_id = request.form.get("customer_id", "").strip()

    if not all([first_name, last_name, customer_id]):
        return jsonify({"status": "error", "error": "All fields are required."})

    db = get_db()
    customer = db.execute(
        "SELECT customer_id, first_name, last_name FROM customers WHERE customer_id = ?",
        (customer_id,),
    ).fetchone()

    if customer is None:
        return jsonify({"status": "not_found"})

    # Case-insensitive name comparison
    names_match = (
        customer["first_name"].lower() == first_name.lower()
        and customer["last_name"].lower() == last_name.lower()
    )

    if names_match:
        return jsonify({"status": "match", "customer_id": customer_id})
    else:
        return jsonify({"status": "mismatch"})


# -------------------------------------------------------
# Scheduling: Step 2 — Book the appointment
# -------------------------------------------------------

@blueprint.route("/book/<customer_id>", methods=["GET"])
@login_required
def book(customer_id):
    """
    Show the appointment booking form for a specific customer.
    The customer_id comes from the URL, set after verification.
    """
    db = get_db()

    # Make sure the customer_id in the URL is real before showing the form
    customer = db.execute(
        "SELECT customer_id, first_name, last_name FROM customers WHERE customer_id = ?",
        (customer_id,),
    ).fetchone()

    if customer is None:
        return jsonify({"error": "Customer not found"}), 404

    # today is used to set the minimum selectable date on the date picker
    today = date.today().isoformat()

    return render_template("appointments/book.html", customer=customer, today=today)


@blueprint.route("/book/<customer_id>", methods=["POST"])
@login_required
def book_save(customer_id):
    """
    Save the new appointment to the database.
    Called via AJAX from the booking form.

    On success: returns the new service_id so the page can redirect
                to the supplies form.
    """
    plumber_id   = session["plumber_id"]
    service_date = request.form.get("service_date", "").strip()
    service_type = request.form.get("service_type", "").strip()
    cost_string  = request.form.get("cost", "").strip()

    # Validate all fields are present
    if not all([service_date, service_type, cost_string]):
        return jsonify({"success": False, "error": "All fields are required."})

    # Convert cost from text to a decimal number
    try:
        cost = float(cost_string)
        if cost < 0:
            raise ValueError("Cost cannot be negative.")
    except ValueError as conversion_error:
        return jsonify({"success": False, "error": str(conversion_error)})

    db = get_db()

    try:
        cursor = db.execute(
            """
            INSERT INTO service_records
                (customer_id, plumber_id, service_date, service_type, cost)
            VALUES
                (?, ?, ?, ?, ?)
            """,
            (customer_id, plumber_id, service_date, service_type, cost),
        )
        db.commit()
        # lastrowid gives us the auto-generated service_id for the new row
        new_service_id = cursor.lastrowid
        return jsonify({"success": True, "service_id": new_service_id})

    except Exception as database_error:
        db.rollback()
        return jsonify({"success": False, "error": str(database_error)})


# -------------------------------------------------------
# Cancellation
# -------------------------------------------------------

@blueprint.route("/cancel", methods=["GET"])
@login_required
def cancel():
    """
    Show the appointment cancellation page.
    The plumber enters a service ID to look up the appointment.
    """
    return render_template("appointments/cancel.html")


@blueprint.route("/cancel/lookup", methods=["POST"])
@login_required
def cancel_lookup():
    """
    Look up an appointment by its service ID and return its details.
    Called via AJAX so the plumber can review the appointment before cancelling.
    """
    service_id = request.form.get("service_id", "").strip()

    if not service_id:
        return jsonify({"exists": False, "error": "Service ID is required."})

    db = get_db()
    appointment = db.execute(
        """
        SELECT sr.service_id, sr.service_date, sr.service_type,
               c.first_name AS customer_first_name,
               c.last_name  AS customer_last_name
        FROM service_records sr
        JOIN customers c ON sr.customer_id = c.customer_id
        WHERE sr.service_id = ?
        """,
        (service_id,),
    ).fetchone()

    if appointment is None:
        return jsonify({"exists": False})

    return jsonify({
        "exists":        True,
        "service_id":    appointment["service_id"],
        "service_date":  appointment["service_date"],
        "service_type":  appointment["service_type"],
        "customer_name": appointment["customer_first_name"] + " " + appointment["customer_last_name"],
    })


@blueprint.route("/cancel", methods=["DELETE"])
@login_required
def cancel_delete():
    """
    Delete an appointment and all of its associated supplies records.
    Called via AJAX (HTTP DELETE) when the plumber confirms the cancellation.

    Uses a database transaction: if deleting the supplies fails,
    the appointment is NOT deleted either — either both succeed or neither does.
    """
    # DELETE requests send data as JSON
    data = request.get_json()

    if not data or "service_id" not in data:
        return jsonify({"success": False, "error": "Service ID is required."})

    service_id = data["service_id"]
    db = get_db()

    try:
        # Step 1: Delete any supplies linked to this appointment
        db.execute(
            "DELETE FROM supplies_records WHERE service_id = ?",
            (service_id,),
        )

        # Step 2: Delete the appointment itself
        db.execute(
            "DELETE FROM service_records WHERE service_id = ?",
            (service_id,),
        )

        db.commit()
        return jsonify({"success": True})

    except Exception as database_error:
        db.rollback()
        return jsonify({"success": False, "error": str(database_error)})
