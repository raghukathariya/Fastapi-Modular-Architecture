"""Role module tests."""


class TestRoleList:
    """List roles endpoint tests."""

    def test_list_roles_requires_auth(self, client):
        """List roles without token returns 401."""
        resp = client.get("/api/roles")
        assert resp.status_code == 401

    def test_list_roles_success(self, client, auth_headers):
        """List roles with token returns list."""
        resp = client.get("/api/roles", headers=auth_headers)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)


class TestRoleCreate:
    """Create role endpoint tests."""

    def test_create_role_success(self, client, auth_headers):
        """Create role succeeds."""
        resp = client.post(
            "/api/roles",
            headers=auth_headers,
            json={
                "name": "Admin",
                "short_code": "ADMIN",
                "description": "Administrator role",
                "permissions": [{"code": "user_create", "name": "Create User"}],
                "is_active": True,
            },
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == "Admin"
        assert data["short_code"] == "ADMIN"
        assert "id" in data

    def test_create_role_duplicate_short_code(self, client, auth_headers):
        """Create role with existing short code returns 400."""
        payload = {
            "name": "Manager",
            "short_code": "MANAGER",
            "permissions": [],
            "is_active": True,
        }
        client.post("/api/roles", headers=auth_headers, json=payload)
        payload["name"] = "Another Manager"
        resp = client.post("/api/roles", headers=auth_headers, json=payload)
        assert resp.status_code == 400


class TestRoleGet:
    """Get role by ID endpoint tests."""

    def test_get_role_success(self, client, auth_headers):
        """Get role by ID returns role."""
        create_resp = client.post(
            "/api/roles",
            headers=auth_headers,
            json={
                "name": "Viewer",
                "short_code": "VIEWER",
                "permissions": [],
                "is_active": True,
            },
        )
        role_id = create_resp.json()["id"]
        resp = client.get(f"/api/roles/{role_id}", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["id"] == role_id
        assert resp.json()["name"] == "Viewer"

    def test_get_role_not_found(self, client, auth_headers):
        """Get non-existent role returns 404."""
        resp = client.get("/api/roles/99999", headers=auth_headers)
        assert resp.status_code == 404


class TestRoleUpdate:
    """Update role endpoint tests."""

    def test_update_role_success(self, client, auth_headers):
        """Update role succeeds."""
        create_resp = client.post(
            "/api/roles",
            headers=auth_headers,
            json={
                "name": "Editor",
                "short_code": "EDITOR",
                "description": "Can edit",
                "permissions": [],
                "is_active": True,
            },
        )
        role_id = create_resp.json()["id"]
        resp = client.patch(
            f"/api/roles/{role_id}",
            headers=auth_headers,
            json={"description": "Can edit content"},
        )
        assert resp.status_code == 200
        assert resp.json()["description"] == "Can edit content"


class TestRoleDelete:
    """Delete role endpoint tests."""

    def test_delete_role_success(self, client, auth_headers):
        """Delete role returns 204."""
        create_resp = client.post(
            "/api/roles",
            headers=auth_headers,
            json={
                "name": "Guest",
                "short_code": "GUEST",
                "permissions": [],
                "is_active": True,
            },
        )
        role_id = create_resp.json()["id"]
        resp = client.delete(f"/api/roles/{role_id}", headers=auth_headers)
        assert resp.status_code == 204
