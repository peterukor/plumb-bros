# ============================================================
# tests/test_supplies.py - Tests for Supplies Request Routes
# ============================================================

import json
import pytest


class TestSuppliesPage:
    """Tests for GET /supplies/request."""

    def test_supplies_redirects_when_not_logged_in(self, client):
        response = client.get("/supplies/request")
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]

    def test_supplies_page_loads(self, auth_client):
        response = auth_client.get("/supplies/request")
        assert response.status_code == 200
        assert b"Request Supplies" in response.data

    def test_supplies_page_prefills_service_id_from_url(self, auth_client):
        """
        If service_id is in the URL query string, the form field
        should already be filled with that value.
        """
        response = auth_client.get("/supplies/request?service_id=42")
        assert response.status_code == 200
        # The value="42" should appear in the rendered HTML
        assert b'value="42"' in response.data


class TestSuppliesPost:
    """Tests for POST /supplies/request."""

    def _create_service_record(self, auth_client):
        """Helper: create a service record to attach supplies to."""
        response = auth_client.post("/appointments/book/5678", data={
            "service_date": "2025-08-01",
            "service_type": "New piping",
            "cost":         "500.00",
        })
        return json.loads(response.data)["service_id"]

    def test_request_supplies_succeeds(self, auth_client):
        """A valid supplies request should be saved successfully."""
        service_id = self._create_service_record(auth_client)

        response = auth_client.post("/supplies/request", data={
            "supplies_needed": "Copper pipes, fittings",
            "supply_status":   "On Order",
            "receive_date":    "2025-08-05",
            "service_id":      str(service_id),
        })
        data = json.loads(response.data)
        assert data["success"] is True

    def test_request_supplies_without_receive_date(self, auth_client):
        """receive_date is optional — omitting it should still succeed."""
        service_id = self._create_service_record(auth_client)

        response = auth_client.post("/supplies/request", data={
            "supplies_needed": "Wrench, sealant",
            "supply_status":   "With Plumber",
            # receive_date is intentionally omitted
            "service_id":      str(service_id),
        })
        data = json.loads(response.data)
        assert data["success"] is True

    def test_request_supplies_invalid_service_id_fails(self, auth_client):
        """Linking supplies to a service ID that doesn't exist should fail."""
        response = auth_client.post("/supplies/request", data={
            "supplies_needed": "Some pipes",
            "supply_status":   "On Order",
            "service_id":      "99999",     # Does not exist
        })
        data = json.loads(response.data)
        assert data["success"] is False
        assert "No appointment found" in data["error"]

    def test_request_supplies_missing_required_fields_fails(self, auth_client):
        """A request without supplies_needed should return an error."""
        service_id = self._create_service_record(auth_client)

        response = auth_client.post("/supplies/request", data={
            # supplies_needed is missing
            "supply_status": "On Order",
            "service_id":    str(service_id),
        })
        data = json.loads(response.data)
        assert data["success"] is False

    def test_request_supplies_invalid_status_fails(self, auth_client):
        """A supply_status value outside the allowed list should be rejected."""
        service_id = self._create_service_record(auth_client)

        response = auth_client.post("/supplies/request", data={
            "supplies_needed": "Pipes",
            "supply_status":   "Stolen",    # Not a valid status
            "service_id":      str(service_id),
        })
        data = json.loads(response.data)
        assert data["success"] is False
