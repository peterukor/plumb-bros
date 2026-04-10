# ============================================================
# app/routes/customers.py - Customer Management Routes
#
# All routes here require the plumber to be logged in.
#
#   GET  /customers/create         -> Show create customer form
#   POST /customers/create         -> Insert new customer into DB (returns JSON)
#   GET  /customers/search         -> Show plumber's full service history
#   GET  /customers/update         -> Show customer lookup + edit form
#   POST /customers/update/lookup  -> Find a customer by ID (returns JSON)
#   PUT  /customers/update         -> Save changes to a customer (returns JSON)
# ============================================================

from flask import Blueprint, render_template, request, jsonify, session
from app.database import get_db
from app.decorators import login_required

blueprint = Blueprint("customers", __name__, url_prefix="/customers")


@blueprint.route("/create", methods=["GET", "POST"])
@login_required
def create():
    """
    GET:  Show the form for creating a new customer account.
    POST: Receive the form data as JSON (sent via AJAX), validate it,
          insert the customer into the database, and return a JSON response.
    """
    if request.method == "GET":
        return render_template("customers/create.html")

    # --- Handle POST (AJAX form submission) ---

    # Read the fields sent from the form
    customer_id    = request.form.get("customer_id", "").strip()
    first_name     = request.form.get("first_name", "").strip()
    last_name      = request.form.get("last_name", "").strip()
    street_address = request.form.get("street_address", "").strip()
    city           = request.form.get("city", "").strip()
    state          = request.form.get("state", "").strip().upper()
    zip_code       = request.form.get("zip_code", "").strip()
    phone_number   = request.form.get("phone_number", "").strip()

    # Make sure all required fields were filled in
    required_fields = [customer_id, first_name, last_name,
                       street_address, city, state, zip_code, phone_number]
    if not all(required_fields):
        return jsonify({"success": False, "error": "All fields are required."})

    db = get_db()

    # Check if a customer with this ID already exists
    existing_customer = db.execute(
        "SELECT customer_id FROM customers WHERE customer_id = ?",
        (customer_id,),
    ).fetchone()

    if existing_customer is not None:
        return jsonify({"success": False, "error": "A customer with this ID already exists."})

    # Insert the new customer record
    db.execute(
        """
        INSERT INTO customers
            (customer_id, first_name, last_name, street_address,
             city, state, zip_code, phone_number)
        VALUES
            (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (customer_id, first_name, last_name, street_address,
         city, state, zip_code, phone_number),
    )
    db.commit()

    return jsonify({"success": True})


@blueprint.route("/search")
@login_required
def search():
    """
    Show the logged-in plumber's complete service history.

    Runs a query that joins all four tables to get plumber details,
    customer details, service details, and any supplies for each job.
    The results are passed directly to the template for rendering.
    """
    plumber_id = session["plumber_id"]
    db = get_db()

    # This query collects everything about each job the plumber has done.
    # LEFT JOIN on supplies_records means jobs without supplies still appear.
    records = db.execute(
        """
        SELECT
            p.first_name        AS plumber_first_name,
            p.last_name         AS plumber_last_name,
            p.plumber_id,
            p.phone_number      AS plumber_phone,
            p.email_address     AS plumber_email,
            c.first_name        AS customer_first_name,
            c.last_name         AS customer_last_name,
            c.customer_id,
            c.street_address,
            c.state,
            c.zip_code,
            c.phone_number      AS customer_phone,
            sr.service_id,
            sr.service_date,
            sr.service_type,
            sr.cost,
            sup.supplies_needed,
            sup.receive_date
        FROM plumbers p
        JOIN service_records sr  ON p.plumber_id   = sr.plumber_id
        JOIN customers c         ON sr.customer_id = c.customer_id
        LEFT JOIN supplies_records sup ON sr.service_id = sup.service_id
        WHERE p.plumber_id = ?
        ORDER BY sr.service_date DESC
        """,
        (plumber_id,),
    ).fetchall()

    return render_template("customers/search.html", records=records)


@blueprint.route("/update", methods=["GET"])
@login_required
def update():
    """
    Show the customer update page.
    The page has two steps handled by AJAX (no full page reloads):
      Step 1: Plumber enters a customer ID to look them up.
      Step 2: If found, the form fills in with their current info for editing.
    """
    return render_template("customers/update.html")


@blueprint.route("/update/lookup", methods=["POST"])
@login_required
def update_lookup():
    """
    Look up a customer by their ID and return their current data as JSON.
    Called via AJAX when the plumber submits the search form on the update page.
    """
    customer_id = request.form.get("customer_id", "").strip()

    if not customer_id:
        return jsonify({"exists": False, "error": "Customer ID is required."})

    db = get_db()
    customer = db.execute(
        """
        SELECT customer_id, first_name, last_name, street_address,
               city, state, zip_code, phone_number
        FROM customers
        WHERE customer_id = ?
        """,
        (customer_id,),
    ).fetchone()

    if customer is None:
        return jsonify({"exists": False})

    # Convert the Row object to a plain dictionary so jsonify can serialize it
    return jsonify({
        "exists":         True,
        "customer_id":    customer["customer_id"],
        "first_name":     customer["first_name"],
        "last_name":      customer["last_name"],
        "street_address": customer["street_address"],
        "city":           customer["city"],
        "state":          customer["state"],
        "zip_code":       customer["zip_code"],
        "phone_number":   customer["phone_number"],
    })


@blueprint.route("/update", methods=["PUT"])
@login_required
def update_save():
    """
    Save changes to a customer's information.
    Receives JSON data from the AJAX request (sent as PUT).
    Only updates fields that were actually changed (not empty).
    Uses a database transaction so either all changes save or none do.
    """
    # PUT requests send data as JSON, not as form fields
    data = request.get_json()

    if not data or "customer_id" not in data:
        return jsonify({"success": False, "error": "Customer ID is required."})

    customer_id = data["customer_id"]

    db = get_db()

    # Build the update queries dynamically based on what fields were provided.
    # This way we don't accidentally overwrite a field with an empty string.

    # Fields that live in the customers table
    customer_table_fields = {
        "first_name": data.get("first_name", "").strip(),
        "last_name":  data.get("last_name", "").strip(),
    }

    # Fields in the customers table (merged — no CustomerInfo table anymore)
    customer_info_fields = {
        "street_address": data.get("street_address", "").strip(),
        "city":           data.get("city", "").strip(),
        "state":          data.get("state", "").strip().upper(),
        "zip_code":       data.get("zip_code", "").strip(),
        "phone_number":   data.get("phone_number", "").strip(),
    }

    # Combine all fields into one update (since customers is one table)
    all_updates = {**customer_table_fields, **customer_info_fields}

    # Keep only the fields that have a non-empty value
    fields_to_update = {key: value for key, value in all_updates.items() if value}

    if not fields_to_update:
        return jsonify({"success": False, "error": "No fields were provided to update."})

    # Build: UPDATE customers SET first_name = ?, city = ? WHERE customer_id = ?
    set_clause = ", ".join(f"{column} = ?" for column in fields_to_update.keys())
    values     = list(fields_to_update.values()) + [customer_id]

    try:
        db.execute(f"UPDATE customers SET {set_clause} WHERE customer_id = ?", values)
        db.commit()
        return jsonify({"success": True, "updated_fields": list(fields_to_update.keys())})
    except Exception as database_error:
        db.rollback()
        return jsonify({"success": False, "error": str(database_error)})
