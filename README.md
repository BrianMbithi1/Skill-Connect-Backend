<!-- ISSUE B12 · Put the API online and write the README · OWNER Godwin (everyone adds their section) -->

# SkillConnect API

The backend for **SkillConnect**, which helps people find and book verified mechanics, plumbers and electricians nearby. It's for jobs like a car that won't start, a blocked drain or a tripping breaker. Customers book a service, providers accept and complete the job, and customers leave a review.

| | |
|---|---|
| Live API docs | `https://skillconnect-api.onrender.com/docs` |
| Database | Supabase (PostgreSQL) |
| Frontend repo | https://github.com/BrianMbithi1/Skill-Connect-Frontend |
| Live site | https://brianmbithi1.github.io/Skill-Connect-Frontend/ |
| ERD | `https://dbdiagram.io/d/<add-link>` (source: [docs/erd.dbml](docs/erd.dbml)) |
| Project board | `https://github.com/users/BrianMbithi1/projects/<number>` |

## Technologies

- **FastAPI**, with interactive docs at `/docs`
- **SQLAlchemy 2**: SQLite on your laptop, **Supabase** PostgreSQL in production
- **JWT** login tokens and **bcrypt** password hashing
- **Google sign-in** (`google-auth`)
- **pytest** + **GitHub Actions**: tests run on every pull request, and the build fails under 80% coverage
- **Docker** + **Render** to run the API, **Supabase** for the database

## Run it on your computer

```bash
git clone https://github.com/BrianMbithi1/Skill-Connect-Backend.git
cd Skill-Connect-Backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env               # then edit the values
uvicorn app.main:app --reload --env-file .env
```

Open http://localhost:8000/docs. On the first start the app creates the tables and adds 3 categories and 4 sample providers.

To make yourself an admin, sign up first, then run:

```bash
python scripts/make_admin.py you@example.com
```

## Environment variables

| Name | What it's for |
|---|---|
| `DATABASE_URL` | The database. Defaults to a local SQLite file; in production, Supabase's Session pooler string. |
| `SECRET_KEY` | Signs login tokens. Use a long random value in production. |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | How long a login lasts (default 120). |
| `CORS_ORIGINS` | Website addresses allowed to call the API, comma-separated. |
| `GOOGLE_CLIENT_ID` | Google OAuth client ID (the same one the frontend uses). |
| `SEED_DEMO_DATA` | `true` adds the sample providers on startup. |

## Endpoints

Every endpoint lives under `/api/v1`. 🔒 means you must be logged in.

| Area | Endpoints | Built by |
|---|---|---|
| Sign up and log in | `POST /auth/register` · `POST /auth/token` · `GET /auth/me` 🔒 | Stephen |
| Google | `POST /auth/google` | Stephen |
| My account | `PATCH /users/me` 🔒 | Stephen |
| Admin | `GET /admin/providers` 🔒 · `PATCH /admin/providers/{id}/verification` 🔒 | Stephen |
| Categories | `GET /categories` · `GET /categories/{slug}` | Brian |
| Services | `GET /services` · `GET /services/{id}` · `POST /services` 🔒 · `PATCH /services/{id}` 🔒 | Brian |
| Providers | `GET /providers` · `GET /providers/{id}` · `GET/PUT /providers/me` 🔒 | Brian |
| Bookings | `POST /bookings` 🔒 · `GET /bookings` 🔒 · `GET /bookings/{id}` 🔒 · `PATCH /bookings/{id}/status` 🔒 · `PATCH /providers/me/availability` 🔒 | Rodha |
| Reviews | `POST /bookings/{id}/review` 🔒 · `GET /providers/{id}/reviews` | Godwin |
| Favourites | `GET /favourites` 🔒 · `POST /favourites` 🔒 · `DELETE /favourites/{id}` 🔒 | Godwin |

**Booking statuses.** A provider moves a booking from `pending` to `accepted` (or `declined`), then `in_progress`, then `completed`. A customer can cancel while it is `pending` or `accepted`. The rules live in [app/booking_flow.py](app/booking_flow.py).

## Testing and mocking

```bash
pytest
```

- **No real database or Google:** tests use a fresh in-memory database each time and a fake Google check, so nothing real is touched. The shared helpers are in [tests/conftest.py](tests/conftest.py).
- **Examples on every schema:** each schema has an example, and a test fails if one is missing.
- **Fake API for the frontend:** to run one without Python, export the spec and serve it with Prism:

```bash
python scripts/export_openapi.py
npx @stoplight/prism-cli mock openapi.json
```

## How new code plugs in

Every file in `app/routers/` that defines `router = APIRouter(...)` is added to the app automatically. Nobody edits `app/main.py` to add their endpoints, which keeps merge conflicts down.

## Deployment

The **database is on Supabase** and the **API runs on Render**.

1. **Supabase:** create a project. Under **Project Settings → Database → Connection string**, copy the **Session pooler** string. Don't create tables by hand: the API creates all 7 on first start, and you can see them in Supabase's Table Editor.
2. **Render:** choose **New → Blueprint** and pick this repo. Render reads [render.yaml](render.yaml). In the dashboard, set:
   - `DATABASE_URL`: the Supabase string
   - `CORS_ORIGINS`: the Vercel address
   - `GOOGLE_CLIENT_ID`
3. Copy the Render service's **Deploy Hook** URL into this repo under **Settings → Secrets and variables → Actions**, as `RENDER_DEPLOY_HOOK_URL`.

After that, every merge into `main` runs the tests and then redeploys.

## Team

| Who | Built |
|---|---|
| Stephen | Sign up, login, Google sign-in, roles, account, admin approval |
| Brian (scrum master) | Database and ERD, categories, services, providers |
| Rodha | API examples and test helpers, bookings |
| Godwin | Project setup, reviews, favourites, deployment |
