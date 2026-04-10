# ============================================================
# tests/test_appointments.py - Tests for Appointment Routes
# ============================================================

import json
import pytest


class TestSchedulePage:
    """Tests for the customer verification step before booking."""

    def test_schedule_page_redirects_when_not_logged_in(self, client):
        response = client.get("/appointments/schedule")
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]

    def test_schedule_page_loads(self, auth_client):
        response = auth_client.get("/appointments/schedule")
        assert response.status_code == 200
        assert b"Customer Verification" in response.data

    def test_verify_existing_customer_match(self, auth_client):
        """
        Submitting the correct name + ID for customer 5678 (seeded in conftest)
        should return status 'match'.
        """
        response = auth_client.post("/appointments/schedule/verify", data={
            "first_name":  "Jane",
            "last_name":   "Smith",
            "customer_id": "5678",
        })
        data = json.loads(response.data)
        assert data["status"] == "match"
        assert data["customer_id"] == "5678"

    def test_verify_customer_not_found(self, auth_client):
        """A customer ID that doesn't exist should return 'not_found'."""
        response = auth_client.post("/appointments/schedule/verify", data={
            "first_name":  "Nobody",
            "last_name":   "Here",
            "customer_id": "0000",
        })
        data = json.loads(response.data)
        assert data["status"] == "not_found"

    def test_verify_customer_name_mismatch(self, auth_client):
        """
        If the customer ID exists but the name is wrong,
        the status should be 'mismatch' (not 'not_found').
        """
        response = auth_client.post("/appointments/schedule/verify", data={
            "first_name":  "Wrong",
            "last_name":   "Name",
            "customer_id": "5678",    # ID exists, but name doesn't match
        })
        data = json.loads(response.data)
        assert data["status"] == "mismatch"


class TestBookAppointment:
    """Tests for POST /appointments/book/<customer_id>."""

    def test_book_page_loads(self, auth_client):
        response = auth_client.get("/appointments/book/5678")
        assert response.status_code == 200
        assert b"Schedule Service Appointment" in response.data

    def test_book_page_returns_404_for_unknown_customer(self, auth_client):
        """Trying to book for a customer ID that doesn't exist should return 404."""
        response = auth_client.get("/appointments/book/9999")
        assert response.status_code == 404

    def test_book_appointment_succeeds(self, auth_client):
        """Submitting a valid booking form should create a service record."""
        response = auth_client.post("/appointments/book/5678", data={
            "service_date": "2025-06-15",
            "service_type": "Leaky faucet",
            "cost":         "150.00",
        })
        data = json.loads(response.data)
        assert data["success"] is True
        assert "service_id" in data

    def test_book_appointment_negative_cost_fails(self, auth_client):
        """A negative cost should be rejected."""
        response = auth_client.post("/appointments/book/5678", data={
            "service_date": "2025-06-15",
            "service_type": "Leaky faucet",
            "cost":         "-50",
        })
        data = json.loads(response.data)
        assert data["success"] is False


class TestCancelAppointment:
    """Tests for the cancel appointment routes."""

    def _create_test_appointment(self, auth_client):
        """Helper: book an appointment so we have something to cancel."""
        response = auth_client.post("/appointments/book/5678", data={
            "service_date": "2025-07-20",
            "service_type": "Broken Pipe",
            "cost":         "300.00",
        })
        return json.loads(response.data)["service_id"]

    def test_cancel_page_loads(self, auth_client):
        response = auth_client.get("/appointments/cancel")
        assert response.status_code == 200
        assert b"Cancel Service Appointment" in response.data

    def test_lookup_existing_appointment(self, auth_client):
        """Looking up a real service ID should return appointment details."""
        service_id = self._create_test_appointment(auth_client)
        response = auth_client.post("/appointments/cancel/lookup", data={
            "service_id": str(service_id)
        })
        data = json.loads(response.data)
        assert data["exists"] is True
        assert data["service_type"] == "Broken Pipe"

    def test_lookup_nonexistent_appointment(self, auth_client):
        """Looking up a service ID that doesn't exist should return exists: false."""
        response = auth_client.post("/appointments/cancel/lookup", data={
            "service_id": "99999"
        })
        data = json.loads(response.data)
        assert data["exists"] is False

    def test_cancel_deletes_appointment(self, auth_client, db):
        """After cancellation, the service record should not be in the database."""
        service_id = self._create_test_appointment(auth_client)

        response = auth_client.delete(
            "/appointments/cancel",
            data=json.dumps({"service_id": service_id}),
            content_type="application/json",
        )
        data = json.loads(response.data)
        assert data["success"] is True

        # Verify the record is gone from the database
        row = db.execute(
            "SELECT service_id FROM service_records WHERE service_id = ?",
            (service_id,),
        ).fetchone()
        assert row is None
