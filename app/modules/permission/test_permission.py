"""Permission module tests."""


class TestPermissionList:
    """List permissions endpoint tests."""

    def test_list_permissions_requires_auth(self, client):
        """List permissions without token returns 401."""
        resp = client.get("/api/permissions")
        assert resp.status_code == 401

    def test_list_permissions_success(self, client, auth_headers):
        """List permissions with token returns list."""
        resp = client.get("/api/permissions", headers=auth_headers)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)


class TestPermissionCreate:
    """Create permission endpoint tests."""

    def test_create_permission_success(self, client, auth_headers):
        """Create permission succeeds."""
        resp = client.post(
            "/api/permissions",
            headers=auth_headers,
            json={
                "module": "user",
                "is_active": True,
                "permission_lists": [
                    {"code": "user_create", "name": "Create User"},
                    {"code": "user_list", "name": "List Users"},
                ],
            },
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["module"] == "user"
        assert len(data["permission_lists"]) == 2
        assert "id" in data

    def test_create_permission_duplicate_module(self, client, auth_headers):
        """Create permission with existing module returns 400."""
        payload = {
            "module": "product",
            "is_active": True,
            "permission_lists": [{"code": "product_create", "name": "Create"}],
        }
        client.post("/api/permissions", headers=auth_headers, json=payload)
        resp = client.post("/api/permissions", headers=auth_headers, json=payload)
        assert resp.status_code == 400


class TestPermissionGet:
    """Get permission by ID endpoint tests."""

    def test_get_permission_success(self, client, auth_headers):
        """Get permission by ID returns permission."""
        create_resp = client.post(
            "/api/permissions",
            headers=auth_headers,
            json={
                "module": "order",
                "is_active": True,
                "permission_lists": [{"code": "order_view", "name": "View Order"}],
            },
        )
        perm_id = create_resp.json()["id"]
        resp = client.get(f"/api/permissions/{perm_id}", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["id"] == perm_id
        assert resp.json()["module"] == "order"

    def test_get_permission_not_found(self, client, auth_headers):
        """Get non-existent permission returns 404."""
        resp = client.get("/api/permissions/99999", headers=auth_headers)
        assert resp.status_code == 404


class TestPermissionUpdate:
    """Update permission endpoint tests."""

    def test_update_permission_success(self, client, auth_headers):
        """Update permission succeeds."""
        create_resp = client.post(
            "/api/permissions",
            headers=auth_headers,
            json={
                "module": "invoice",
                "is_active": True,
                "permission_lists": [],
            },
        )
        perm_id = create_resp.json()["id"]
        resp = client.patch(
            f"/api/permissions/{perm_id}",
            headers=auth_headers,
            json={"is_active": False},
        )
        assert resp.status_code == 200
        assert resp.json()["is_active"] is False


class TestPermissionDelete:
    """Delete permission endpoint tests."""

    def test_delete_permission_success(self, client, auth_headers):
        """Delete permission returns 204."""
        create_resp = client.post(
            "/api/permissions",
            headers=auth_headers,
            json={
                "module": "report",
                "is_active": True,
                "permission_lists": [],
            },
        )
        perm_id = create_resp.json()["id"]
        resp = client.delete(f"/api/permissions/{perm_id}", headers=auth_headers)
        assert resp.status_code == 204
