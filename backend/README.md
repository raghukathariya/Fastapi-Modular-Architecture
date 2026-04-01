# FastAPI Auth API

A FastAPI project with Auth, User, Permission, and Role modules. Uses **MongoDB** for the User module and **PostgreSQL** for Permission and Role modules. Built with SOLID and DRY principles, featuring repository pattern with base interfaces and dependency injection.

## Features

- **Authentication**: JWT-based auth with login, register, logout, forgot-password, reset-password
- **Security**: Rate limiting, security headers, configurable CORS, password policy, trusted host
- **Logging**: Environment-aware logging (human-readable in dev, JSON in production)
- **Error handling**: Global exception handler with safe error responses in production

## Architecture

- **SOLID & DRY**: Base repositories, response mappers (`from_entity`), shared utilities (`get_or_404`)
- **Dependency Inversion**: Repository interfaces with concrete implementations (MongoDB/PostgreSQL)
- **Layered**: Router → Service → Repository

## Project Structure

```
├── ruff.toml                  # Ruff lint/format config
app/
├── main.py                    # Application entry point
├── config/
│   └── settings.py            # Pydantic settings (env vars)
├── core/
│   ├── database.py            # PostgreSQL (async SQLAlchemy)
│   ├── mongodb.py             # MongoDB (Beanie)
│   ├── security.py            # JWT, password hashing
│   ├── security_middleware.py # Security headers (X-Frame-Options, HSTS, etc.)
│   ├── rate_limit.py          # Rate limiting (slowapi)
│   ├── logging.py             # Env-based logging (dev/prod)
│   ├── password_validation.py # Password strength validation
│   ├── dependencies.py        # DI wiring (repos, services)
│   ├── utils.py               # get_or_404 helper
│   ├── schemas.py             # Shared PermissionItemBase
│   ├── openapi.py             # OpenAPI customization
│   ├── db_safety.py           # Pagination bounds, safe raw query helper
│   ├── db_exceptions.py       # DatabaseError (no internal leak)
│   └── repositories/
│       ├── base_interface.py       # Common CRUD contract
│       ├── base_postgres_repository.py
│       └── base_mongo_repository.py
└── modules/
    ├── auth/                  # Login, register, logout, password reset
    │   ├── router.py
    │   ├── service.py
    │   └── schemas.py
    ├── user/                  # User CRUD (MongoDB)
    │   ├── router.py
    │   ├── service.py
    │   ├── schemas.py
    │   ├── models.py
    │   └── repositories/
    │       ├── interface.py
    │       └── mongo_user_repository.py
    ├── common/                # Common module (upload, shared routes/models/schemas)
    │   ├── router.py          # Upload routes
    │   ├── service.py
    │   ├── schemas.py
    │   ├── models.py
    │   └── validator.py
    ├── permission/            # Permission CRUD (PostgreSQL)
    │   ├── router.py
    │   ├── service.py
    │   ├── schemas.py
    │   ├── models.py
    │   └── repositories/
    │       ├── interface.py
    │       └── postgres_permission_repository.py
    └── role/                  # Role CRUD (PostgreSQL)
        ├── router.py
        ├── service.py
        ├── schemas.py
        ├── models.py
        └── repositories/
            ├── interface.py
            └── postgres_role_repository.py
```

## Setup

### Using Docker

**Full stack** (app + PostgreSQL + MongoDB):

```bash
docker compose up --build
```

API available at http://localhost:8000

**Check database connectivity:**

```bash
# Via health endpoint (after starting app)
curl http://localhost:8000/health/db

# Or run standalone script
python scripts/check_db.py
```

### PostgreSQL migrations (Alembic)

Schema is managed by Alembic. Run migrations before starting the app.

**Run migrations:**

```bash
# Docker
docker compose run --rm app alembic upgrade head

# Local (with venv)
alembic upgrade head
```

**Create a new migration** after changing models:

```bash
alembic revision --autogenerate -m "description"
```

**Other commands:**

| Command                | Purpose                                                |
| ---------------------- | ------------------------------------------------------ |
| `alembic upgrade head` | Apply all pending migrations                           |
| `alembic downgrade -1` | Undo the last migration                                |
| `alembic current`      | Show current revision                                  |
| `alembic history`      | List migration history                                 |
| `alembic stamp head`   | Mark DB as migrated without running (for existing DBs) |

**Existing database with tables?** Mark as migrated without running: `alembic stamp head`

### Local development

1. Create virtual environment and install dependencies:

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

3. Ensure PostgreSQL and MongoDB are running. Update `.env` with your database credentials.

4. Run the application:

```bash
uvicorn app.main:app --reload --port 8000
```

# Linting

Run Ruff manually:

```bash
ruff check .
ruff format .
```

## API field validation

Uses Pydantic built-in validation (`Field`, `BeforeValidator`, `Annotated`) in `app/core/field_types.py`:

| Type                                  | Fields                      | Behavior                                          |
| ------------------------------------- | --------------------------- | ------------------------------------------------- |
| `Username`                            | `user_name`                 | Lowercase, alphanumeric + underscore, 2–64 chars  |
| `ModuleName`                          | `module`                    | Lowercase, alphanumeric + underscore              |
| `ShortCodeOptional`                   | `short_code`                | Uppercase, alphanumeric + underscore (e.g. ADMIN) |
| `PermissionCode`                      | `code` (PermissionItemBase) | Lowercase, alphanumeric + underscore              |
| `Mobile`                              | `mobile`                    | 10–20 chars, digits and +, spaces, hyphens        |
| `StrippedStr` / `StrippedStrOptional` | Names, descriptions         | Trim whitespace                                   |

Password validation uses `app/core/password_validation.py` (configurable via settings).

## Configuration

Key environment variables (see `.env`):

| Variable                     | Description                                        | Default       |
| ---------------------------- | -------------------------------------------------- | ------------- |
| `ENV`                        | Environment (`development` / `production`)         | `development` |
| `CORS_ORIGINS`               | Comma-separated allowed origins (`*` for dev only) | `*`           |
| `ALLOWED_HOSTS`              | Comma-separated hosts for TrustedHostMiddleware    | (empty)       |
| `RATE_LIMIT_ENABLED`         | Enable rate limiting                               | `true`        |
| `RATE_LIMIT_AUTH`            | Auth endpoints limit (login, register, etc.)       | `5/minute`    |
| `RATE_LIMIT_DEFAULT`         | General API limit                                  | `100/minute`  |
| `DISABLE_DOCS_IN_PRODUCTION` | Hide /docs, /redoc in production                   | `true`        |
| `PASSWORD_MIN_LENGTH`        | Minimum password length                            | `8`           |
| `PASSWORD_REQUIRE_UPPERCASE` | Require uppercase letter                           | `true`        |
| `PASSWORD_REQUIRE_LOWERCASE` | Require lowercase letter                           | `true`        |
| `PASSWORD_REQUIRE_DIGIT`     | Require digit                                      | `true`        |
| `PASSWORD_REQUIRE_SPECIAL`   | Require special character                          | `true`        |
| `SEED_ADMIN_EMAIL`           | Create admin user on first run if no users exist   | (empty=skip)  |
| `SEED_ADMIN_PASSWORD`        | Seed admin password (must meet password policy)    | (empty=skip)  |

**First login:** Set `SEED_ADMIN_EMAIL` and `SEED_ADMIN_PASSWORD` in `.env` to auto-create an admin user (`admin` / your email) when the app starts with an empty database.

## Security

### Security Headers

All responses include:

- `X-Content-Type-Options: nosniff` – Prevent MIME sniffing
- `X-Frame-Options: DENY` – Prevent clickjacking
- `X-XSS-Protection: 1; mode=block` – XSS filter
- `Referrer-Policy: strict-origin-when-cross-origin`
- `Permissions-Policy` – Restrict browser features
- `Strict-Transport-Security` – HSTS (production only)

### Rate Limiting

- Auth endpoints (login, register, forgot-password, reset-password): 5 requests/minute per IP
- General API: 100 requests/minute per IP
- Client IP is read from `X-Forwarded-For` when behind a proxy
- Returns HTTP 429 when limit exceeded

### Password Policy

Passwords must meet:

- Minimum 8 characters (configurable)
- At least one uppercase letter
- At least one lowercase letter
- At least one digit
- At least one special character
- Maximum 128 characters (DoS prevention)

Set `PASSWORD_REQUIRE_*=false` in `.env` to relax rules for development.

### Production Checklist

- Set `ENV=production`
- Set `CORS_ORIGINS` to your frontend domain(s), e.g. `https://app.example.com`
- Set `ALLOWED_HOSTS` to your API domain(s)
- Use a strong `JWT_SECRET_KEY`
- OpenAPI docs are disabled when `DISABLE_DOCS_IN_PRODUCTION=true` and `ENV=production`

## Logging

- **Development**: Human-readable format, DEBUG level, console output
- **Production**: JSON format, INFO level, suitable for log aggregation

Use `get_logger("app.module")` from `app.core.logging`:

```python
from app.core.logging import get_logger
logger = get_logger("app.my_module")
logger.error("Error occurred", exc_info=True, extra={"path": "/api/users"})
```

## File upload

Centralized upload for single or multiple files. Returns `upload_id` to store in entity fields.

| Endpoint                     | Description           |
| ---------------------------- | --------------------- |
| `POST /api/uploads`          | Upload single file    |
| `POST /api/uploads/multiple` | Upload multiple files |
| `GET /uploads/{filename}`    | Serve uploaded file   |

**Flow:** Upload file → get `upload_id` → store in entity field (e.g. `user.avatar_id`, `role.icon_id`).

**Config:** `UPLOAD_DIR`, `UPLOAD_MAX_SIZE_MB`, `UPLOAD_ALLOWED_EXTENSIONS`

**Example (User avatar):** Upload via `POST /api/uploads`, then `PATCH /api/users/{id}` with `{"avatar_id": "<upload_id>"}`.

## Auth

Use the JWT token in the `Authorization` header:

```
Authorization: Bearer <your-jwt-token>
```

## Database

| Module     | Database                | Repository                                            |
| ---------- | ----------------------- | ----------------------------------------------------- |
| User       | MongoDB (Beanie)        | MongoUserRepository → BaseMongoRepository             |
| Permission | PostgreSQL (SQLAlchemy) | PostgresPermissionRepository → BasePostgresRepository |
| Role       | PostgreSQL (SQLAlchemy) | PostgresRoleRepository → BasePostgresRepository       |

Tables/collections are auto-created on startup.

### Database safety

- **Transactions**: PostgreSQL uses session-scoped transactions (commit on success, rollback on error). MongoDB supports multi-document transactions via `mongo_transaction()`.
- **SQL injection**: All queries use parameterized/bound parameters (SQLAlchemy ORM or `text()` with params). Never concatenate user input into raw SQL.
- **Pagination**: `skip` and `limit` are clamped to safe bounds (max 1000 limit, 100k offset) to prevent DoS.
- **Error handling**: DB errors are caught, logged, and re-raised as `DatabaseError` without exposing internal details to clients.

## Testing

Run tests (no database required - uses in-memory fakes):

**Local (with venv):**

```bash
pip install -r requirements.txt
pytest -v
```

**Docker:**

```bash
docker compose run --rm app pytest -v
```

A tabular report (grouped by module) is printed after tests complete.

**Other useful commands:**

| Command                                   | Description                       |
| ----------------------------------------- | --------------------------------- |
| `pytest -v`                               | Run all tests with verbose output |
| `pytest app/test_main.py -v`              | Run only main/health tests        |
| `pytest app/modules/auth/test_auth.py -v` | Run only auth tests               |
| `pytest -k "test_login" -v`               | Run tests matching a name pattern |
| `pytest --tb=short`                       | Shorter tracebacks on failure     |

**Test structure (colocated with modules):**

- `app/test_main.py` - Root, health endpoints
- `app/modules/auth/test_auth.py` - Login, register, logout, forgot-password
- `app/modules/user/test_user.py` - User CRUD
- `app/modules/permission/test_permission.py` - Permission CRUD
- `app/modules/role/test_role.py` - Role CRUD
- `app/modules/common/test_common.py` - Common module (upload, etc.)

Shared fixtures in `conftest.py` (root). Uses fake repositories for isolated tests without MongoDB/PostgreSQL.

## Docs

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

_Note: In production with `DISABLE_DOCS_IN_PRODUCTION=true`, these endpoints are disabled._
