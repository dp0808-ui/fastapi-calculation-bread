# FastAPI BREAD Calculator (with User Profile & Password Change)

A FastAPI application implementing BREAD (Browse, Read, Edit, Add, Delete) operations, JWT authentication, a User Profile & Password Change feature, Playwright end-to-end tests, GitHub Actions CI/CD, and automated Docker Hub deployment.

## Repository & Container Image

- **GitHub Repository:** https://github.com/dp0808-ui/fastapi-calculation-bread
- **Docker Hub Image:** `dp2268/fastapi-calculator2:latest` (`linux/amd64`, digest `d01d4fd8ac75`)

## Key Features & Endpoints

- **Auth & UI Pages:** `/register`, `/login`, `/calculations-ui`, `/profile-ui`, `/docs`
- **Calculations:** BREAD endpoints and `/calculate`
- **Profile & Security:**
  - `GET /profile` — Fetch current authenticated user profile
  - `PATCH /profile` — Update profile details (with conflict handling)
  - `POST /profile/password` — Verify current password and rotate password hash

## Project Structure

- `main.py` — FastAPI app entry point and router registration
- `auth.py` — Password hashing/verification and `get_current_user` dependency
- `models.py` — SQLAlchemy ORM models
- `schemas.py` & `schemas/` — Core Pydantic schemas and `schemas/profile.py` (re-exported cleanly via `schemas/__init__.py`)
- `routers/profile.py` — `/profile` and `/profile/password` routes
- `services/profile.py` — Profile update and password change business logic
- `static/profile.html` & `static/login.html` — Frontend pages
- `tests/` — Unit, integration, and Playwright E2E tests (including `tests/test_e2e_profile.py`)
- `.github/workflows/ci-cd.yml` — Automated test, E2E, and Docker Hub build/push pipeline

## Local Setup (PowerShell)

1. Start the local PostgreSQL container (`bread-pg` on port `5433`):
   ```powershell
   docker start bread-pg
   ```
2. Set environment variables:
   ```powershell
   $env:DATABASE_URL = "postgresql://postgres:postgres@127.0.0.1:5433/fastapi_calc"
   $env:JWT_SECRET_KEY = "local-demo-secret-key-at-least-32-bytes-long"
   ```
3. Run the API server:
   ```powershell
   python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
   ```

## Database Migrations

No schema-altering migrations were required beyond the existing user/calculation tables. If you add new columns or tables later with Alembic:

```powershell
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

## Running Tests

Unit and integration tests (excluding browser E2E specs):

```powershell
python -m pytest -v --ignore=tests/test_e2e_calculations.py --ignore=tests/test_e2e_profile.py
```

Playwright E2E tests (against a running server with `APP_BASE_URL` / `--base-url`):

```powershell
$env:APP_BASE_URL = "[http://127.0.0.1:8000](http://127.0.0.1:8000)"
python -m pytest -v tests/test_e2e_calculations.py tests/test_e2e_profile.py
```

## Docker Hub Usage

```bash
docker pull dp2268/fastapi-calculator2:latest
docker run -p 8000:8000 \
  -e DATABASE_URL="postgresql://postgres:postgres@host.docker.internal:5433/fastapi_calc" \
  -e JWT_SECRET_KEY="replace-with-a-32-plus-byte-secret-key" \
  dp2268/fastapi-calculator2:latest
```

## Reflection

Integrating the User Profile & Password Change feature surfaced practical full-stack and DevOps issues that unit tests alone would not have caught:

- **Module & import shadowing:** Having both a root `schemas.py` and a `schemas/` package caused import collisions until `schemas/__init__.py` cleanly re-exported the root schemas without breaking `schemas/profile.py`.
- **Merge & selector mismatches:** Resolving a conflict in `routers/profile.py` and aligning Playwright with `static/login.html` (`#email` / `#password`) plus Playwright's `data=` request signature fixed the CI failures.
- **End-to-end verification:** Pairing `pytest` unit/integration coverage with live Playwright checks and automated Docker Hub pushes to `dp2268/fastapi-calculator2` made releases repeatable.
