"""User module tests."""


class TestUserList:
    """List users endpoint tests."""

    def test_list_users_requires_auth(self, client):
        """List users without token returns 401."""
        resp = client.get("/api/users")
        assert resp.status_code == 401

    def test_list_users_success(self, client, auth_headers):
        """List users with token returns list."""
        resp = client.get("/api/users", headers=auth_headers)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)


class TestUserCreate:
    """Create user endpoint tests."""

    def test_create_user_requires_auth(self, client):
        """Create user without token returns 401."""
        resp = client.post(
            "/api/users",
            json={
                "user_name": "createuser",
                "first_name": "Create",
                "last_name": "User",
                "email": "create@example.com",
                "password": "Password123!",
            },
        )
        assert resp.status_code == 401

    def test_create_user_success(self, client, auth_headers):
        """Create user with token succeeds."""
        resp = client.post(
            "/api/users",
            headers=auth_headers,
            json={
                "user_name": "createduser",
                "first_name": "Created",
                "last_name": "User",
                "email": "created@example.com",
                "password": "Password123!",
            },
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["user_name"] == "createduser"
        assert data["email"] == "created@example.com"
        assert "id" in data

    def test_create_user_duplicate_email(self, client, auth_headers):
        """Create user with existing email returns 400."""
        payload = {
            "user_name": "dup1",
            "first_name": "Dup",
            "last_name": "One",
            "email": "duplicate@example.com",
            "password": "Password123!",
        }
        client.post("/api/users", headers=auth_headers, json=payload)
        payload["user_name"] = "dup2"
        resp = client.post("/api/users", headers=auth_headers, json=payload)
        assert resp.status_code == 400


class TestUserGetMe:
    """Get current user endpoint tests."""

    def test_get_me_success(self, client, auth_headers):
        """Get me returns current user."""
        resp = client.get("/api/users/me", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["email"] == "test@example.com"
        assert data["user_name"] == "testuser"


class TestUserGetById:
    """Get user by ID endpoint tests."""

    def test_get_user_success(self, client, auth_headers):
        """Get user by ID returns user."""
        create_resp = client.post(
            "/api/users",
            headers=auth_headers,
            json={
                "user_name": "getuser",
                "first_name": "Get",
                "last_name": "User",
                "email": "get@example.com",
                "password": "Password123!",
            },
        )
        user_id = create_resp.json()["id"]
        resp = client.get(f"/api/users/{user_id}", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["id"] == user_id

    def test_get_user_not_found(self, client, auth_headers):
        """Get non-existent user returns 404."""
        resp = client.get("/api/users/nonexistent-id", headers=auth_headers)
        assert resp.status_code == 404


class TestUserUpdate:
    """Update user endpoint tests."""

    def test_update_user_success(self, client, auth_headers):
        """Update user succeeds."""
        create_resp = client.post(
            "/api/users",
            headers=auth_headers,
            json={
                "user_name": "updateuser",
                "first_name": "Update",
                "last_name": "User",
                "email": "update@example.com",
                "password": "Password123!",
            },
        )
        user_id = create_resp.json()["id"]
        resp = client.patch(
            f"/api/users/{user_id}",
            headers=auth_headers,
            json={"first_name": "Updated"},
        )
        assert resp.status_code == 200
        assert resp.json()["first_name"] == "Updated"


class TestUserDelete:
    """Delete user endpoint tests."""

    def test_delete_user_success(self, client, auth_headers):
        """Delete user returns 204."""
        create_resp = client.post(
            "/api/users",
            headers=auth_headers,
            json={
                "user_name": "deleteuser",
                "first_name": "Delete",
                "last_name": "User",
                "email": "delete@example.com",
                "password": "Password123!",
            },
        )
        user_id = create_resp.json()["id"]
        resp = client.delete(f"/api/users/{user_id}", headers=auth_headers)
        assert resp.status_code == 204
