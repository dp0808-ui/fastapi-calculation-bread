# FastAPI Calculation BREAD Application

A full-stack FastAPI application implementing **BREAD** (Browse, Read, Edit, Add, Delete) operations for user-specific calculations, backed by PostgreSQL, SQLAlchemy, Pydantic, JWT authentication, Playwright end-to-end tests, Docker, and GitHub Actions CI/CD.

## Links
- **GitHub Repository:** https://github.com/dp0808-ui/fastapi-calculation-bread
- **Docker Hub Repository:** https://hub.docker.com/r/dp2268/fastapi-calculator2

## Features
- **User Authentication:** Secure registration (`/register`), login (`/login`), and JWT-protected calculation routes scoped to the authenticated user.
- **BREAD API Endpoints:**
  - `GET /calculations` — **Browse:** Retrieve all calculations belonging to the logged-in user.
  - `GET /calculations/{id}` — **Read:** Retrieve details of a specific calculation by ID.
  - `PUT /calculations/{id}` / `PATCH /calculations/{id}` — **Edit:** Update an existing calculation's operation and operands.
  - `POST /calculations` — **Add:** Create a new calculation (`add`, `subtract`, `multiply`, `divide`) and persist the result.
  - `DELETE /calculations/{id}` — **Delete:** Remove a calculation by ID without affecting other records.
- **Front-End UI (`/calculations-ui`):** Web workspace with forms for adding, reading by ID, editing, deleting, and browsing calculations, including client-side validation for numeric inputs and valid operation types.
- **Automated Testing & CI/CD:** Unit, integration, and Playwright E2E tests (covering positive and negative scenarios) automated via GitHub Actions with Docker image builds pushed to Docker Hub.

## Environment Variables
Configure the following environment variables before running locally:

| Variable | Description | Example |
| :--- | :--- | :--- |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://postgres:postgres@127.0.0.1:5433/fastapi_calc` |
| `JWT_SECRET_KEY` | Secret key used to sign JWTs (32+ chars recommended) | `your-32-plus-character-secret-key` |

## Running Locally

### 1. Clone the repository
```bash
git clone [https://github.com/dp0808-ui/fastapi-calculation-bread.git](https://github.com/dp0808-ui/fastapi-calculation-bread.git)
cd fastapi-calculation-bread
```

### 2. Start PostgreSQL (using Docker)
If you do not have a local PostgreSQL instance ready on port `5432`, run an isolated container on port `5433`:
```powershell
docker run -d --name bread-pg `
  -e POSTGRES_USER=postgres `
  -e POSTGRES_PASSWORD=postgres `
  -e POSTGRES_DB=fastapi_calc `
  -p 5433:5432 `
  postgres:16
```

### 3. Install dependencies
```powershell
pip install -r requirements.txt
playwright install
```

### 4. Set environment variables & start FastAPI
```powershell
$env:DATABASE_URL = "postgresql://postgres:postgres@127.0.0.1:5433/fastapi_calc"
$env:JWT_SECRET_KEY = "local-demo-secret-key-at-least-32-bytes-long"

python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

### 5. Access the Application
- **Health Check:** `http://127.0.0.1:8000/`
- **Interactive API Docs (Swagger):** `http://127.0.0.1:8000/docs`
- **Register:** `http://127.0.0.1:8000/register`
- **Login:** `http://127.0.0.1:8000/login`
- **Calculations Workspace (BREAD UI):** `http://127.0.0.1:8000/calculations-ui`

## Running with Docker Hub Image
```bash
docker pull dp2268/fastapi-calculator2:latest
docker run -d --name fastapi-calc \
  -e DATABASE_URL="postgresql://postgres:postgres@host.docker.internal:5433/fastapi_calc" \
  -e JWT_SECRET_KEY="local-demo-secret-key-at-least-32-bytes-long" \
  -p 8000:8000 \
  dp2268/fastapi-calculator2:latest
```

## Running Tests Locally

Make sure `DATABASE_URL` and `JWT_SECRET_KEY` are set and PostgreSQL is running.

- **Run unit and integration tests:**
  ```bash
  python -m pytest
  ```
- **Run Playwright E2E tests:**
  ```bash
  python -m pytest -v tests/test_e2e_calculations.py
  ```

## CI/CD Pipeline
GitHub Actions (`.github/workflows/ci-cd.yml`) automatically runs on pushes to `main`:
1. **`test` job:** Spins up PostgreSQL, installs dependencies and Playwright browsers, and executes the full test suite.
2. **`deploy` job:** Builds the Docker image and pushes it to `dp2268/fastapi-calculator2` on Docker Hub upon passing tests.

---

# Project Reflection

## Overview
For this assignment, I implemented full BREAD (Browse, Read, Edit, Add, Delete) functionality for user-owned calculations in FastAPI (`https://github.com/dp0808-ui/fastapi-calculation-bread`), connected it to a PostgreSQL database and front-end workspace (`/calculations-ui`), expanded automated testing with Playwright, and wired everything into GitHub Actions and Docker Hub (`https://hub.docker.com/r/dp2268/fastapi-calculator2`).

## What Went Well
- **Authentication & Data Isolation:** Scoping calculation queries and mutations to the authenticated user via JWT worked reliably across both the REST API and the browser UI.
- **BREAD & UI Integration:** All five operations (`GET /calculations`, `GET /calculations/{id}`, `PUT`/`PATCH /calculations/{id}`, `POST /calculations`, and `DELETE /calculations/{id}`) matched the workspace controls and persisted cleanly.
- **CI/CD Automation:** GitHub Actions run #28 passed both the `test` and `deploy` jobs, confirming automated verification and container publishing.

## Challenges & Debugging Experiences
- **Schema & Validation Mismatches:** Resolving `422` errors on `UserAuthRequest` and `500` errors from mapping `Calculation` fields (`a`/`b`/`type`) to `operation`/`operands` reinforced the value of keeping ORM models, Pydantic schemas, and UI payloads aligned.
- **Front-End & E2E Timing:** Fixing the `/register` to `/login` redirect race (`ERR_ABORTED`), passing JSON bodies properly in Playwright's `APIRequestContext.post`, and accounting for integer vs. float JSON serialization (`20` vs. `20.0`) made the end-to-end suite much more deterministic.
- **Local Environment & Database Setup:** A password authentication failure on the local port `5432` PostgreSQL instance initially blocked startup. Isolating a fresh PostgreSQL container (`bread-pg`) on port `5433` with explicit `DATABASE_URL` and `JWT_SECRET_KEY` values let me verify the live UI and capture all BREAD screenshots without touching existing host services.

## Key Takeaways
- **CLO3, CLO10–CLO13:** Strict Pydantic validation, per-user authorization checks, and combined unit/Playwright coverage catch regressions that status-code-only tests miss.
- **CLO4 & CLO9:** Reproducible environment configuration and containerized databases are essential for bridging local development, CI runners, and Docker Hub deployments.
