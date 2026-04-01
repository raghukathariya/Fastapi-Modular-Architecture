"""Common module tests (upload)."""


class TestUploadSingle:
    """Single file upload tests."""

    def test_upload_single_requires_auth(self, client):
        """Upload without token returns 401."""
        resp = client.post(
            "/api/uploads",
            files={"file": ("test.txt", b"hello", "text/plain")},
        )
        assert resp.status_code == 401

    def test_upload_single_success(self, client, auth_headers):
        """Upload single file returns upload_id."""
        resp = client.post(
            "/api/uploads",
            headers=auth_headers,
            files={"file": ("avatar.png", b"fake-png-content", "image/png")},
        )
        assert resp.status_code == 201
        data = resp.json()
        assert "upload_id" in data
        assert data["filename"] == "avatar.png"
        assert data["content_type"] == "image/png"
        assert data["size"] == len(b"fake-png-content")

    def test_upload_single_invalid_type_rejected(self, client, auth_headers):
        """Upload with disallowed extension returns 400."""
        resp = client.post(
            "/api/uploads",
            headers=auth_headers,
            files={"file": ("script.exe", b"binary", "application/octet-stream")},
        )
        assert resp.status_code == 400


class TestUploadMultiple:
    """Multiple file upload tests."""

    def test_upload_multiple_success(self, client, auth_headers):
        """Upload multiple files returns list of upload_ids."""
        resp = client.post(
            "/api/uploads/multiple",
            headers=auth_headers,
            files=[
                ("files", ("a.txt", b"content1", "text/plain")),
                ("files", ("b.png", b"content2", "image/png")),
            ],
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["count"] == 2
        assert len(data["uploads"]) == 2
        assert all("upload_id" in u for u in data["uploads"])
