# ============================================================
# app/routes/supplies.py - Supplies Request Routes
#
# All routes here require the plumber to be logged in.
#
#   GET  /supplies/request  -> Show the request supplies form
#   POST /supplies/request  -> Save the supplies request to the DB (returns JSON)
#
# The supplies form is usually reached after booking an appointment,
# but it can also be accessed directly from the login page by choosing
# "Request Supplies" as the transaction type.
# ============================================================

from flask import Blueprint, render_template, request, jsonify
from app.database import get_db
from app.decorators import login_required

blueprint = Blueprint("supplies", __name__, url_prefix="/supplies")


@blueprint.route("/request", methods=["GET"])
@login_required
def request_supplies():
    """
    Show the supplies request form.

    If the plumber just booked an appointment, the service_id will be
    in the URL as a query parameter (e.g., /supplies/request?service_id=5).
    We pre-fill that field in the form so the plumber doesn't have to type it.
    """
    # Get service_id from the URL query string, default to empty string
    service_id = request.args.get("service_id", "")
    return render_template("supplies/request.html", service_id=service_id)


@blueprint.route("/request", methods=["POST"])
@login_required
def request_supplies_save():
    """
    Save the supplies request to the database.
    Called via AJAX from the supplies request form.
    """
    supplies_needed = request.form.get("supplies_needed", "").strip()
    supply_status   = request.form.get("supply_status", "").strip()
    receive_date    = request.form.get("receive_date", "").strip()
    service_id      = request.form.get("service_id", "").strip()

    # Validate the required fields
    if not all([supplies_needed, supply_status, service_id]):
        return jsonify({"success": False, "error": "Supplies, status, and service ID are required."})

    # Validate that the supply_status is one of the expected values
    valid_statuses = ["With Plumber", "On Order"]
    if supply_status not in valid_statuses:
        return jsonify({"success": False, "error": "Invalid supply status."})

    # receive_date is optional — store None if not provided
    receive_date_value = receive_date if receive_date else None

    db = get_db()

    # Verify the service_id actually exists before linking supplies to it
    service_exists = db.execute(
        "SELECT service_id FROM service_records WHERE service_id = ?",
        (service_id,),
    ).fetchone()

    if service_exists is None:
        return jsonify({"success": False, "error": "No appointment found with that Service ID."})

    try:
        db.execute(
            """
            INSERT INTO supplies_records
                (service_id, supplies_needed, supply_status, receive_date)
            VALUES
                (?, ?, ?, ?)
            """,
            (service_id, supplies_needed, supply_status, receive_date_value),
        )
        db.commit()
        return jsonify({"success": True})

    except Exception as database_error:
        db.rollback()
        return jsonify({"success": False, "error": str(database_error)})
