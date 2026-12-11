# IT Asset Management System

A RESTful IT Asset Management API built with Python and FastAPI. The application manages IT assets, employees, asset assignments, and user authentication, with PostgreSQL persistence and Docker-based deployment.

**Live API:** https://it-asset-management-api-zxv9.onrender.com

**API Documentation:** https://it-asset-management-api-zxv9.onrender.com/docs

**GitHub Repository:** https://github.com/Gunjan1201/it-asset-management

**GitHub Repository:** https://github.com/Gunjan1201/it-asset-management-frontend

**Frontend URL:** https://it-asset-management-frontend.netlify.app/

## Project Overview

The IT Asset Management System provides a centralized API for managing organizational IT equipment and tracking asset assignments.

The application supports asset lifecycle management, employee records, assignment tracking, user authentication, and role-based access control.

It also integrates with an external REST API to demonstrate asynchronous HTTP communication, response validation, and error handling.

## Architecture

```text
                  API Client
             (Swagger / HTTP Client)
                       |
                       v
                FastAPI Application
                       |
          +------------+------------+
          |            |            |
          v            v            v
       Assets      Employees    Assignments
          |            |            |
          +------------+------------+
                       |
                       v
                SQLAlchemy ORM
                       |
                       v
                Neon PostgreSQL

                External API
                       ^
                       |
                  HTTPX Client
```

The application runs inside a Docker container and is deployed on Render. Neon PostgreSQL provides persistent database storage independently of the application container.

## Technology Stack

| Category | Technologies |
|---|---|
| Language | Python 3.15 |
| API Framework | FastAPI |
| Data Validation | Pydantic |
| ORM | SQLAlchemy |
| Database | PostgreSQL, SQLite |
| Database Migrations | Alembic |
| Authentication | JWT, PyJWT |
| Password Hashing | Argon2, pwdlib |
| HTTP Client | HTTPX |
| Testing | pytest, HTTPX |
| Code Quality | Ruff |
| Package Management | uv |
| Containerization | Docker, Docker Compose |
| Database Hosting | Neon |
| Application Hosting | Render |
| Version Control | Git, GitHub |

## Features

### Asset Management
- Create, retrieve, update, and delete IT asset records.
- Track asset tags, names, categories, manufacturers, and model numbers.
- Maintain purchase details, warranty information, and asset status.
- Track asset locations.
- Search, filter, and paginate asset records.

### Employee Management
- Maintain employee records and organizational details.
- Track employee numbers, departments, job titles, and active status.
- Search employees using multiple fields.
- Filter and paginate employee records.

### Asset Assignments
- Assign IT assets to employees.
- Track assignment and return dates.
- Maintain assignment notes.
- Retrieve assignment history.
- Filter assignments by employee, asset, and assignment status.

### Authentication and Authorization
- User registration and login.
- JWT-based authentication.
- Secure password hashing using Argon2.
- Role-based access control.
- Admin and IT Technician roles.
- Protected API endpoints.
- Public registration cannot assign administrative privileges.

### External API Integration
- Asynchronous HTTP requests using HTTPX.
- Integration with JSONPlaceholder.
- Pydantic validation of external API responses.
- Timeout and connection error handling.
- HTTP error handling.
- Invalid JSON and response validation handling.

### Application Reliability
- Centralized exception handling.
- Request logging.
- Request processing-time tracking.
- Environment-based configuration.
- Automated tests for application services and API behavior.

## Live Application

The application is deployed on Render and uses Neon PostgreSQL.

| Resource | URL |
|---|---|
| Live API | https://it-asset-management-api-zxv9.onrender.com |
| Swagger UI | https://it-asset-management-api-zxv9.onrender.com/docs |
| Health Check | https://it-asset-management-api-zxv9.onrender.com/health |

The free Render service may spin down after inactivity. The first request after it sleeps can take approximately one minute to respond.

## Local Development Setup

### Prerequisites

- Python 3.15
- uv
- Git
- PostgreSQL (optional for local development)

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
JWT_SECRET_KEY=replace_with_a_secret_at_least_32_characters
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
LOG_LEVEL=INFO
```

For local SQLite development, leave `DATABASE_URL` unset. The application uses its local SQLite database by default.

To use PostgreSQL, add:

```env
DATABASE_URL=postgresql://username:password@hostname/database?sslmode=require
```

Replace the example connection string with your own database credentials.

Never commit `.env` or database credentials to GitHub.

### 4. Run database migrations

```bash
uv run alembic upgrade head
```

### 5. Start the application

```bash
uv run uvicorn it_asset_management.main:app --reload
```

The API will be available at:

```text
http://localhost:8000
```

Swagger documentation:

```text
http://localhost:8000/docs
```

Health check:

```text
http://localhost:8000/health
```

## Database Configuration

The application supports SQLite for local development and PostgreSQL for hosted deployment.

Database configuration is managed through environment variables.

SQLAlchemy provides database interaction, while Alembic manages schema migrations.

The production deployment uses Neon PostgreSQL.

Existing SQLite records were migrated to PostgreSQL, including asset, employee, user, and assignment records. Foreign-key relationships and record counts were verified after migration.

## Docker Setup

The application includes a Dockerfile and Docker Compose configuration.

### Build and start the application

```bash
docker compose up -d --build
```

### Check running containers

```bash
docker compose ps
```

### View application logs

```bash
docker compose logs -f api
```

### Stop the application

```bash
docker compose down
```

The Docker image installs production dependencies and runs FastAPI using a dedicated non-root application user.

The application connects to the configured PostgreSQL database rather than storing production records inside the container.

## API Endpoints

The API uses versioned routes under `/api/v1`.

| Resource | Endpoint |
|---|---|
| Health | `GET /health` |
| User Registration | `POST /api/v1/users/register` |
| User Login | `POST /api/v1/users/login` |
| Assets | `/api/v1/assets/` |
| Employees | `/api/v1/employees/` |
| Assignments | `/api/v1/assignments/` |
| External Users | `GET /api/v1/external/users/{user_id}` |

Protected endpoints require a valid JWT access token.

For complete request and response schemas, parameters, and available operations, use the Swagger documentation.

## Testing

The project includes automated tests for API endpoints, authentication, authorization, database behavior, validation, services, and external API failure scenarios.

Run the test suite:

```bash
uv run pytest
```

Check code quality:

```bash
uv run ruff check .
```

Check formatting:

```bash
uv run ruff format --check .
```

## Deployment

The application is deployed using:

- **GitHub:** Source code and version control.
- **Docker:** Application containerization.
- **Render:** Application hosting.
- **Neon:** Managed PostgreSQL database.

Deployment workflow:

1. Push application changes to the GitHub `capstone` branch.
2. Render builds the Docker image from the repository.
3. Render starts the FastAPI application.
4. FastAPI connects to Neon PostgreSQL using environment variables.
5. The API becomes accessible through its public HTTPS URL.

Production credentials are configured through Render environment variables and are not stored in the repository.

## Security Considerations

- Passwords are hashed using Argon2.
- JWT authentication protects restricted endpoints.
- Role-based permissions control access.
- Environment variables keep application secrets outside source code.
- Database connections use PostgreSQL SSL configuration.
- Docker runs the application as a non-root user.
- External API requests include timeout and error handling.

## Future Improvements

- Frontend dashboard for IT asset management.
- Asset depreciation and lifecycle reporting.
- Audit logs for asset changes.
- Advanced reporting and analytics.
- Automated notifications for warranty expiration.
- CI/CD pipeline with automated testing.

## Author

**Gunjan Bhoi**

GitHub: https://github.com/Gunjan1201

Project: [IT Asset Management System](https://github.com/Gunjan1201/it-asset-management)
