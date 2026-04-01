"""Auth module tests."""


class TestAuthLogin:
    """Login endpoint tests."""

    def test_login_success(self, client):
        """Login with valid credentials returns token."""
        client.post(
            "/api/auth/register",
            json={
                "user_name": "logintest",
                "first_name": "Login",
                "last_name": "Test",
                "email": "login@example.com",
                "password": "Password123!",
            },
        )
        resp = client.post(
            "/api/auth/login",
            json={"email": "login@example.com", "password": "Password123!"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "user" in data
        assert data["user"]["email"] == "login@example.com"

    def test_login_invalid_password(self, client):
        """Login with wrong password returns 401."""
        client.post(
            "/api/auth/register",
            json={
                "user_name": "wrongpass",
                "first_name": "Wrong",
                "last_name": "Pass",
                "email": "wrong@example.com",
                "password": "Correct123!",
            },
        )
        resp = client.post(
            "/api/auth/login",
            json={"email": "wrong@example.com", "password": "Wrongpass1!"},
        )
        assert resp.status_code == 401

    def test_login_nonexistent_user(self, client):
        """Login with non-existent email returns 401."""
        resp = client.post(
            "/api/auth/login",
            json={"email": "nonexistent@example.com", "password": "AnyPass1!"},
        )
        assert resp.status_code == 401


class TestAuthRegister:
    """Register endpoint tests."""

    def test_register_weak_password_rejected(self, client):
        """Register with weak password returns 422."""
        resp = client.post(
            "/api/auth/register",
            json={
                "user_name": "weakuser",
                "first_name": "Weak",
                "last_name": "User",
                "email": "weak@example.com",
                "password": "short",  # No uppercase, digit, special
            },
        )
        assert resp.status_code == 422

    def test_register_success(self, client):
        """Register creates user successfully."""
        resp = client.post(
            "/api/auth/register",
            json={
                "user_name": "newuser",
                "first_name": "New",
                "last_name": "User",
                "email": "new@example.com",
                "password": "Password123!",
            },
        )
        assert resp.status_code == 200
        assert "message" in resp.json()

    def test_register_duplicate_email(self, client):
        """Register with existing email returns 400."""
        payload = {
            "user_name": "firstuser",
            "first_name": "First",
            "last_name": "User",
            "email": "dup@example.com",
            "password": "Password123!",
        }
        client.post("/api/auth/register", json=payload)
        payload["user_name"] = "seconduser"
        resp = client.post("/api/auth/register", json=payload)
        assert resp.status_code == 400


class TestAuthLogout:
    """Logout endpoint tests."""

    def test_logout_with_token(self, client, auth_headers):
        """Logout with valid token succeeds."""
        resp = client.post("/api/auth/logout", headers=auth_headers)
        assert resp.status_code == 200

    def test_logout_without_token(self, client):
        """Logout without token returns 401."""
        resp = client.post("/api/auth/logout")
        assert resp.status_code == 401


class TestAuthForgotPassword:
    """Forgot password endpoint tests."""

    def test_forgot_password_always_succeeds(self, client):
        """Forgot password returns 200 (no email leak)."""
        resp = client.post(
            "/api/auth/forgot-password",
            json={"email": "any@example.com"},
        )
        assert resp.status_code == 200


class TestAuthResetPassword:
    """Reset password endpoint tests."""

    def test_reset_password_invalid_token(self, client):
        """Reset password with invalid token returns 400."""
        resp = client.post(
            "/api/auth/reset-password",
            json={"token": "invalid-token", "password": "Newpassword123!"},
        )
        assert resp.status_code == 400
