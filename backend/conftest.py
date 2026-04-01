"""Shared pytest fixtures for all tests (root conftest)."""
import re
import tempfile
from collections import defaultdict

import pytest
from unittest.mock import MagicMock
from fastapi.testclient import TestClient

from app.main import create_app
from app.core.dependencies import (
    get_user_repository,
    get_permission_repository,
    get_role_repository,
)
from app.modules.user.repositories.interface import UserRepositoryInterface
from app.modules.user.schemas import UserCreate
from app.modules.permission.repositories.interface import PermissionRepositoryInterface
from app.modules.role.repositories.interface import RoleRepositoryInterface
from app.modules.common.router import get_upload_service
from app.modules.common.service import UploadService
from app.core.security import get_password_hash


# --- Fake Repositories ---
class FakeUserRepository(UserRepositoryInterface):
    """In-memory fake for unit testing without MongoDB."""

    def __init__(self):
        self.users: dict[str, MagicMock] = {}
        self._id_counter = 0

    def _next_id(self) -> str:
        self._id_counter += 1
        return f"user-{self._id_counter}"

    async def get_by_id(self, user_id: str):
        return self.users.get(user_id)

    async def get_by_email(self, email: str):
        for u in self.users.values():
            if getattr(u, "email", None) == email:
                return u
        return None

    async def get_by_username(self, user_name: str):
        for u in self.users.values():
            if getattr(u, "user_name", None) == user_name:
                return u
        return None

    async def get_all(self, skip: int = 0, limit: int = 100):
        return list(self.users.values())[skip : skip + limit]

    async def create(self, data: UserCreate):
        user = MagicMock()
        user.id = self._next_id()
        user.user_name = data.user_name
        user.first_name = data.first_name
        user.last_name = data.last_name
        user.middle_name = getattr(data, "middle_name", None)
        user.email = data.email
        user.password = get_password_hash(data.password)
        user.mobile = data.mobile
        user.gender = data.gender
        user.is_active = data.is_active
        user.role_ids = data.role_ids
        user.avatar_id = getattr(data, "avatar_id", None)
        user.deleted_at = None
        user.created_at = None
        user.updated_at = None
        self.users[str(user.id)] = user
        return user

    async def update(self, user, data):
        if hasattr(data, "model_dump"):
            data = data.model_dump(exclude_unset=True)
        if "password" in data and data["password"]:
            data["password"] = get_password_hash(data["password"])
        for k, v in data.items():
            setattr(user, k, v)
        return user

    async def delete(self, user):
        user.deleted_at = "deleted"


class FakeUploadService(UploadService):
    """In-memory upload for tests - saves to temp dir, skips MongoDB."""

    def __init__(self):
        super().__init__(upload_dir=tempfile.mkdtemp())

    async def _create_upload_record(
        self,
        *,
        upload_id: str,
        filename: str,
        original_filename: str,
        content_type: str,
        size: int,
        path: str,
        user_id: str | None,
    ):
        """Return mock instead of inserting into MongoDB."""
        return MagicMock(
            upload_id=upload_id,
            filename=filename,
            original_filename=original_filename,
            content_type=content_type,
            size=size,
            path=path,
        )


class FakePermissionRepository(PermissionRepositoryInterface):
    """In-memory fake for testing without PostgreSQL."""

    def __init__(self):
        self.permissions: dict[int, MagicMock] = {}
        self._id_counter = 0

    def _next_id(self) -> int:
        self._id_counter += 1
        return self._id_counter

    async def get_by_id(self, id: int):
        return self.permissions.get(id)

    async def get_by_module(self, module: str):
        for p in self.permissions.values():
            if getattr(p, "module", None) == module:
                return p
        return None

    async def get_all(self, skip: int = 0, limit: int = 100):
        return list(self.permissions.values())[skip : skip + limit]

    async def create(self, data: dict):
        perm = MagicMock()
        perm.id = self._next_id()
        perm.module = data.get("module", "")
        perm.is_active = data.get("is_active", True)
        perm.permission_lists = data.get("permission_lists", [])
        perm.created_at = None
        perm.updated_at = None
        perm.deleted_at = None
        self.permissions[perm.id] = perm
        return perm

    async def update(self, perm, data: dict):
        for k, v in data.items():
            if v is not None:
                setattr(perm, k, v)
        return perm

    async def delete(self, perm):
        perm.deleted_at = "deleted"


class FakeRoleRepository(RoleRepositoryInterface):
    """In-memory fake for testing without PostgreSQL."""

    def __init__(self):
        self.roles: dict[int, MagicMock] = {}
        self._id_counter = 0

    def _next_id(self) -> int:
        self._id_counter += 1
        return self._id_counter

    async def get_by_id(self, id: int):
        return self.roles.get(id)

    async def get_by_short_code(self, short_code: str):
        for r in self.roles.values():
            if getattr(r, "short_code", None) == short_code:
                return r
        return None

    async def get_all(self, skip: int = 0, limit: int = 100):
        return list(self.roles.values())[skip : skip + limit]

    async def create(self, data: dict):
        role = MagicMock()
        role.id = self._next_id()
        role.name = data.get("name", "")
        role.short_code = data.get("short_code", "")
        role.description = data.get("description", "")
        role.permissions = data.get("permissions", [])
        role.is_active = data.get("is_active", True)
        role.redirect_after_login = data.get("redirect_after_login", "/admin/dashboard")
        role.created_at = None
        role.updated_at = None
        role.deleted_at = None
        self.roles[role.id] = role
        return role

    async def update(self, role, data: dict):
        for k, v in data.items():
            if v is not None:
                setattr(role, k, v)
        return role

    async def delete(self, role):
        role.deleted_at = "deleted"


# --- Fixtures ---
@pytest.fixture
def fake_user_repository():
    return FakeUserRepository()


@pytest.fixture
def fake_permission_repository():
    return FakePermissionRepository()


@pytest.fixture
def fake_role_repository():
    return FakeRoleRepository()


@pytest.fixture
def app(fake_user_repository, fake_permission_repository, fake_role_repository):
    """Create test app with fake repositories."""
    test_app = create_app(skip_db_init=True)
    test_app.state.limiter.enabled = False  # Disable rate limiting in tests
    test_app.dependency_overrides[get_user_repository] = lambda: fake_user_repository
    test_app.dependency_overrides[get_permission_repository] = lambda: fake_permission_repository
    test_app.dependency_overrides[get_role_repository] = lambda: fake_role_repository
    test_app.dependency_overrides[get_upload_service] = lambda: FakeUploadService()
    return test_app


@pytest.fixture
def client(app):
    """Test client."""
    return TestClient(app)


@pytest.fixture
def auth_headers(client):
    """Register, login, and return auth headers."""
    client.post(
        "/api/auth/register",
        json={
            "user_name": "testuser",
            "first_name": "Test",
            "last_name": "User",
            "email": "test@example.com",
            "password": "Password123!",
        },
    )
    resp = client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "Password123!"},
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


# --- Tabular report plugin ---
_test_results: list[tuple[str, str, str, str]] = []


def _parse_nodeid(nodeid: str) -> tuple[str, str, str]:
    """Parse nodeid to (module, class, test). E.g. app/modules/auth/test_auth.py::TestAuthLogin::test_login_success"""
    # app/modules/auth/test_auth.py::TestAuthLogin::test_login_success
    match = re.match(r"app/([^:]+)::([^:]+)::([^\s]+)", nodeid)
    if match:
        filepath, cls, test = match.groups()
        module = filepath.replace("test_", "").replace(".py", "").replace("/", ".")
        return (module, cls, test)
    # app/test_main.py::test_root
    match = re.match(r"app/([^:]+)::([^\s]+)", nodeid)
    if match:
        filepath, test = match.groups()
        module = filepath.replace("test_", "").replace(".py", "").replace("/", ".")
        return (module, "", test)
    return ("", "", nodeid)


def _module_display_name(module: str) -> str:
    if module == "test_main":
        return "main"
    parts = module.split(".")
    return parts[-1] if parts else module


def pytest_runtest_logreport(report):
    """Collect test results for tabular report (receives report, no recursion)."""
    if report.when == "call":
        status = "PASSED" if report.passed else "FAILED"
        module, cls, test = _parse_nodeid(report.nodeid)
        _test_results.append((module, cls, test, status))


def _write_pie_chart(tr, passed: int, failed: int, width: int = 40):
    """Write ASCII pie chart (proportional bar) for passed vs failed."""
    total = passed + failed
    if total == 0:
        return
    tr.write_line("")
    tr.write_line("  Results (pie chart)")
    tr.write_line("  " + "─" * (width + 22))
    passed_w = int(round(width * passed / total)) if total else 0
    failed_w = width - passed_w
    passed_bar = "█" * passed_w
    failed_bar = "░" * failed_w
    pct_p = 100 * passed / total if total else 0
    pct_f = 100 * failed / total if total else 0
    bar = f"│{passed_bar}{failed_bar}│"
    tr.write_line(f"  Passed {passed:>3} ({pct_p:5.1f}%) {bar}")
    tr.write_line(f"  Failed {failed:>3} ({pct_f:5.1f}%) {bar}  █ passed  ░ failed")
    tr.write_line("  " + "─" * (width + 22))


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    """Print tabular report after tests complete (uses terminal reporter for visibility)."""
    if not _test_results:
        return
    tr = terminalreporter
    by_module = defaultdict(list)
    for module, cls, test, status in _test_results:
        by_module[module].append((cls, test, status))
    passed = sum(1 for r in _test_results if r[3] == "PASSED")
    failed = len(_test_results) - passed
    tr.write_sep("=", "TEST REPORT (by module)")
    _write_pie_chart(tr, passed, failed)
    tr.write_line(f"\nSummary: {passed} passed, {failed} failed\n")
    tr.write_line("| Module    | Passed | Failed | Total |")
    tr.write_line("|-----------|--------|--------|-------|")
    for module in sorted(by_module.keys(), key=lambda m: (m != "test_main", m)):
        tests = by_module[module]
        p = sum(1 for t in tests if t[2] == "PASSED")
        f = len(tests) - p
        name = _module_display_name(module)
        tr.write_line(f"| {name:<9} | {p:>6} | {f:>6} | {len(tests):>5} |")
    tr.write_line("\n" + "-" * 60)
    for module in sorted(by_module.keys(), key=lambda m: (m != "test_main", m)):
        tests = by_module[module]
        name = _module_display_name(module)
        tr.write_line(f"\n{name.upper()} Module")
        tr.write_line("| Test Class           | Test                                | Status  |")
        tr.write_line("|----------------------|-------------------------------------|---------|")
        for cls, test, status in tests:
            cls_d = (cls or "—")[:22].ljust(22)
            test_d = test[:35].ljust(35)
            tr.write_line(f"| {cls_d} | {test_d} | {status:<7} |")
    tr.write_line("\n" + "=" * 60)
