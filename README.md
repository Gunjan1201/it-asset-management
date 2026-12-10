
# IT Asset Management API

A RESTful API built with Python and FastAPI for managing IT assets, employees, and asset assignments. The application includes JWT authentication, role-based access control, database migrations, input validation, and automated testing.

## Features

- **Asset Management:** Create, view, update, delete, and track IT assets.
- **Employee Management:** Manage employee records and department information.
- **Asset Assignments:** Assign assets to employees and record returns.
- **Authentication:** Secure registration and login using JWT access tokens.
- **Password Security:** Argon2 password hashing.
- **Role-Based Access Control:** Separate administrator and IT technician permissions.
- **Admin Bootstrap:** Secure CLI process for creating the initial administrator.
- **Pagination and Filtering:** Filter and search assets, employees, and assignments.
- **Database Migrations:** Manage database schema changes using Alembic.
- **Centralized Error Handling:** Consistent API error responses.
- **Request Logging:** Capture HTTP methods, response statuses, and processing times.
- **Automated Testing:** Unit and API integration tests using pytest.

## Technology Stack

| Category | Technologies |
|---|---|
| Language | Python |
| API Framework | FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy |
| Data Validation | Pydantic |
| Database Migrations | Alembic |
| Authentication | JWT (PyJWT) |
| Password Hashing | Argon2 |
| Configuration | Pydantic Settings |
| Testing | pytest, HTTPX |
| Code Quality | Ruff |
| Package Management | uv |
| ASGI Server | Uvicorn |

## Project Architecture

```text
it-asset-management/
│
├── src/
│   └── it_asset_management/
│       ├── database/
│       │   ├── auth.py
│       │   ├── connection.py
│       │   ├── dependencies.py
│       │   └── permissions.py
│       │
│       ├── models/
│       │   ├── asset.py
│       │   ├── assignment.py
│       │   ├── employee.py
│       │   ├── enums.py
│       │   ├── roles.py
│       │   └── user.py
│       │
│       ├── routers/
│       │   ├── asset.py
│       │   ├── assignment.py
│       │   ├── employee.py
│       │   └── user.py
│       │
│       ├── schemas/
│       ├── services/
│       │
│       ├── config.py
│       ├── create_admin.py
│       ├── exception_handlers.py
│       ├── logging_config.py
│       ├── main.py
│       ├── middleware.py
│       └── security.py
│
├── migrations/
│   └── versions/
│
├── tests/
├── data/
├── .env.example
├── .gitignore
├── alembic.ini
├── pyproject.toml
└── README.md
```

*The architecture above describes the main application structure. Keep the tree aligned with the actual files in your repository.*

## Requirements

- Python 3.15
- uv
- Git

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Gunjan1201/it-asset-management.git
cd it-asset-management
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file in the project root.

```env
JWT_SECRET_KEY=replace_with_a_secure_secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
LOG_LEVEL=INFO
```

Generate a secure JWT secret:

```bash
uv run python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Copy the generated value into `JWT_SECRET_KEY`.

Never commit your `.env` file or expose your JWT secret.

### 4. Apply database migrations

```bash
uv run alembic upgrade head
```

### 5. Create the administrator account

```bash
uv run python -m it_asset_management.create_admin
```

Follow the prompts to create the initial administrator account.

### 6. Start the API

```bash
uv run uvicorn it_asset_management.main:app --reload
```

The API will be available at:

http://127.0.0.1:8000

## API Documentation

FastAPI automatically generates interactive API documentation.

| Resource | URL |
|---|---|
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| OpenAPI Schema | http://127.0.0.1:8000/openapi.json |
| Health Check | http://127.0.0.1:8000/health |

## Authentication and Authorization

The API uses JWT bearer authentication.

### Authentication workflow

1. Register a user account.
2. Log in using the registered credentials.
3. Receive a JWT access token.
4. Include the token in the Authorization header.
5. Access protected API endpoints based on the user's role.

Example:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

### User roles

| Role | Permissions |
|---|---|
| Administrator | Full asset management and employee administration |
| IT Technician | View assets and employees, manage permitted asset operations and assignments |

Public registration creates IT Technician accounts by default. Administrator accounts are created through the CLI bootstrap process.

## API Endpoints

All API routes use the `/api/v1` prefix.

| Method | Endpoint | Description |
|---|---|---|
| POST | `/users/register` | Register a user |
| POST | `/users/login` | Authenticate and receive JWT |
| POST | `/assets/` | Create an asset |
| GET | `/assets/` | List and filter assets |
| GET | `/assets/{asset_id}` | Retrieve an asset |
| PUT | `/assets/{asset_id}` | Update an asset |
| DELETE | `/assets/{asset_id}` | Delete an asset |
| POST | `/employees/` | Create an employee |
| GET | `/employees/` | List and search employees |
| GET | `/employees/{employee_id}` | Retrieve an employee |
| PUT | `/employees/{employee_id}` | Update an employee |
| POST | `/assignments/` | Assign an asset |
| GET | `/assignments/` | List and filter assignments |
| POST | `/assignments/{assignment_id}/return` | Return an assigned asset |

Use Swagger UI to inspect request schemas, response formats, and required authorization.

## Database Migrations

Alembic manages database schema changes.

Apply migrations:

```bash
uv run alembic upgrade head
```

Check the current migration:

```bash
uv run alembic current
```

View migration history:

```bash
uv run alembic history
```

Generate a new migration after changing database models:

```bash
uv run alembic revision --autogenerate -m "describe your change"
```

## Testing

Run the complete test suite:

```bash
uv run pytest
```

Run tests with verbose output:

```bash
uv run pytest -v
```

Run code quality checks:

```bash
uv run ruff check .
```

Automatically fix supported linting issues:

```bash
uv run ruff check . --fix
```

## Security Considerations

- Passwords are hashed using Argon2.
- JWT tokens are signed using a configurable secret.
- Protected endpoints require authentication.
- Role-based authorization restricts administrative operations.
- Database errors and unexpected application errors return controlled responses.
- Environment secrets are stored outside source code.

## Future Improvements

- PostgreSQL database support.
- Docker containerization.
- Automated CI/CD using GitHub Actions.
- Frontend dashboard.
- Asset lifecycle reporting and analytics.
- Cloud deployment.
- Integration with enterprise identity providers.

## Author

Gunjan Bhoi

