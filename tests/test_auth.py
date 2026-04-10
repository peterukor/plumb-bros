# ============================================================
# tests/test_auth.py - Tests for Login and Logout
# ============================================================

import pytest


class TestLoginPage:
    """Tests for the GET /login route (loading the page)."""

    def test_login_page_loads(self, client):
        """The login page should return a 200 status and show the form."""
        response = client.get("/login")
        assert response.status_code == 200
        assert b"Plumber Login" in response.data

    def test_root_url_redirects_to_login(self, client):
        """Visiting the root URL (/) should redirect to /login."""
        response = client.get("/")
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]


class TestLoginPost:
    """Tests for the POST /login route (submitting the form)."""

    def test_valid_login_redirects(self, client):
        """
        A correct set of credentials should redirect to the chosen
        transaction page. We pick 'search' which maps to /customers/search.
        """
        response = client.post("/login", data={
            "first_name":       "Test",
            "last_name":        "Plumber",
            "password":         "Admin@1",
            "plumber_id":       "1234",
            "phone_number":     "555-123-4567",
            "transaction_type": "search",
        })
        # A redirect means login succeeded
        assert response.status_code == 302
        assert "/customers/search" in response.headers["Location"]

    def test_wrong_password_stays_on_login(self, client):
        """A wrong password should keep the user on the login page."""
        response = client.post("/login", data={
            "first_name":       "Test",
            "last_name":        "Plumber",
            "password":         "WRONG1!",
            "plumber_id":       "1234",
            "phone_number":     "555-123-4567",
            "transaction_type": "search",
        })
        assert response.status_code == 200
        assert b"Invalid credentials" in response.data

    def test_wrong_plumber_id_stays_on_login(self, client):
        """An incorrect plumber ID should fail login."""
        response = client.post("/login", data={
            "first_name":       "Test",
            "last_name":        "Plumber",
            "password":         "Admin@1",
            "plumber_id":       "9999",        # Wrong ID
            "phone_number":     "555-123-4567",
            "transaction_type": "search",
        })
        assert response.status_code == 200
        assert b"Invalid credentials" in response.data

    def test_wrong_name_stays_on_login(self, client):
        """An incorrect name should fail login."""
        response = client.post("/login", data={
            "first_name":       "Wrong",        # Wrong name
            "last_name":        "Name",
            "password":         "Admin@1",
            "plumber_id":       "1234",
            "phone_number":     "555-123-4567",
            "transaction_type": "search",
        })
        assert response.status_code == 200
        assert b"Invalid credentials" in response.data

    def test_email_required_when_checkbox_checked(self, client):
        """
        If the email confirmation checkbox is checked but no email
        is provided, the server should return an error.
        """
        response = client.post("/login", data={
            "first_name":       "Test",
            "last_name":        "Plumber",
            "password":         "Admin@1",
            "plumber_id":       "1234",
            "phone_number":     "555-123-4567",
            "transaction_type": "search",
            "email_confirm":    "on",
            # email_address is intentionally missing
        })
        assert response.status_code == 200
        assert b"Email address is required" in response.data

    def test_login_sets_session(self, client):
        """After a successful login, the session should contain the plumber_id."""
        with client:
            client.post("/login", data={
                "first_name":       "Test",
                "last_name":        "Plumber",
                "password":         "Admin@1",
                "plumber_id":       "1234",
                "phone_number":     "555-123-4567",
                "transaction_type": "search",
            })
            from flask import session
            assert session.get("plumber_id") == "1234"
            assert session.get("plumber_name") == "Test Plumber"


class TestLogout:
    """Tests for the GET /logout route."""

    def test_logout_clears_session(self, auth_client):
        """Logging out should remove the plumber from the session."""
        with auth_client:
            auth_client.get("/logout")
            from flask import session
            assert "plumber_id" not in session

    def test_logout_redirects_to_login(self, auth_client):
        """After logging out, the user should be sent to the login page."""
        response = auth_client.get("/logout")
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]
