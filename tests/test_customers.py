# ============================================================
# tests/test_customers.py - Tests for Customer Routes
# ============================================================

import json
import pytest


class TestLoginRequired:
    """These routes should redirect to login if not authenticated."""

    def test_create_redirects_when_not_logged_in(self, client):
        response = client.get("/customers/create")
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]

    def test_search_redirects_when_not_logged_in(self, client):
        response = client.get("/customers/search")
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]

    def test_update_redirects_when_not_logged_in(self, client):
        response = client.get("/customers/update")
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]


class TestCreateCustomer:
    """Tests for POST /customers/create."""

    def test_create_page_loads(self, auth_client):
        """The create customer page should load for logged-in plumbers."""
        response = auth_client.get("/customers/create")
        assert response.status_code == 200
        assert b"Create New Customer Account" in response.data

    def test_create_new_customer_succeeds(self, auth_client):
        """Submitting valid data for a new customer should succeed."""
        response = auth_client.post("/customers/create", data={
            "customer_id":    "1111",
            "first_name":     "Alice",
            "last_name":      "Johnson",
            "street_address": "10 Elm St",
            "city":           "Jersey City",
            "state":          "NJ",
            "zip_code":       "07302",
            "phone_number":   "555-111-2222",
        })
        data = json.loads(response.data)
        assert data["success"] is True

    def test_create_duplicate_customer_fails(self, auth_client):
        """
        Trying to create a customer with an ID that already exists
        should return an error (not crash or silently overwrite).
        Customer ID 5678 is pre-seeded in conftest.py.
        """
        response = auth_client.post("/customers/create", data={
            "customer_id":    "5678",           # Already exists in the test DB
            "first_name":     "Jane",
            "last_name":      "Smith",
            "street_address": "99 Oak Ave",
            "city":           "Newark",
            "state":          "NJ",
            "zip_code":       "07102",
            "phone_number":   "555-987-6543",
        })
        data = json.loads(response.data)
        assert data["success"] is False
        assert "already exists" in data["error"]

    def test_create_missing_fields_fails(self, auth_client):
        """Submitting the form with missing fields should return an error."""
        response = auth_client.post("/customers/create", data={
            "customer_id": "2222",
            "first_name":  "Bob",
            # last_name, address, etc. are missing
        })
        data = json.loads(response.data)
        assert data["success"] is False


class TestSearchCustomer:
    """Tests for GET /customers/search."""

    def test_search_page_loads(self, auth_client):
        """The search page should load without errors."""
        response = auth_client.get("/customers/search")
        assert response.status_code == 200
        assert b"Service History" in response.data

    def test_search_shows_no_records_message(self, auth_client):
        """
        The test plumber has no service records yet, so the 'no records'
        message should appear.
        """
        response = auth_client.get("/customers/search")
        assert b"No service records found" in response.data


class TestUpdateCustomer:
    """Tests for the customer update lookup and save routes."""

    def test_update_page_loads(self, auth_client):
        response = auth_client.get("/customers/update")
        assert response.status_code == 200
        assert b"Update Customer Information" in response.data

    def test_lookup_existing_customer(self, auth_client):
        """Looking up customer 5678 (seeded in conftest) should return their data."""
        response = auth_client.post("/customers/update/lookup", data={
            "customer_id": "5678"
        })
        data = json.loads(response.data)
        assert data["exists"] is True
        assert data["first_name"] == "Jane"
        assert data["last_name"] == "Smith"

    def test_lookup_nonexistent_customer(self, auth_client):
        """Looking up a customer that doesn't exist should return exists: false."""
        response = auth_client.post("/customers/update/lookup", data={
            "customer_id": "9999"
        })
        data = json.loads(response.data)
        assert data["exists"] is False

    def test_update_customer_city(self, auth_client, db):
        """Sending a PUT request should update the specified fields."""
        auth_client.put(
            "/customers/update",
            data=json.dumps({
                "customer_id": "5678",
                "city":        "Hoboken",    # Change just the city
            }),
            content_type="application/json",
        )
        # Check the database directly to confirm the change was saved
        row = db.execute(
            "SELECT city FROM customers WHERE customer_id = ?", ("5678",)
        ).fetchone()
        assert row["city"] == "Hoboken"
