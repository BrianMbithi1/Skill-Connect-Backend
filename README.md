# SkillConnect API

This is the backend for SkillConnect, an app that helps people find a mechanic, plumber or electrician they can trust. A customer books a job, the provider accepts it and does the work, and the customer leaves a review at the end.

The website that uses this API is in [Skill-Connect-Frontend](https://github.com/BrianMbithi1/Skill-Connect-Frontend).

## Links

- **API docs:** https://skill-connect-backend-nine.vercel.app/docs
- **Live site:** https://skill-connect-frontend-three.vercel.app/
- **ERD:** https://dbdiagram.io/d/6b238f21a0e1079a3a822793

## What we used

- FastAPI
- SQLAlchemy, with SQLite on our laptops and Supabase (PostgreSQL) online
- JWT tokens for logging in, and bcrypt for passwords
- Google sign-in
- pytest for testing
- Vercel for hosting, deployed through GitHub Actions

## Running it on your laptop

```bash
git clone https://github.com/BrianMbithi1/Skill-Connect-Backend.git
cd Skill-Connect-Backend
python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env
uvicorn app.main:app --reload --env-file .env
```

Then open http://localhost:8000/docs. The first time it runs, it creates the database and adds a few sample providers so there's something to look at.

To make yourself an admin, sign up first and then run:

```bash
python scripts/make_admin.py you@example.com
```

## Settings

These go in your `.env` file (and in Vercel for the live API):

- `DATABASE_URL`: where the data is stored. On your laptop, keep the SQLite one from `.env.example`.
- `SECRET_KEY`: used to sign login tokens. Make it long and random online.
- `ACCESS_TOKEN_EXPIRE_MINUTES`: how long a login lasts (120 by default).
- `CORS_ORIGINS`: the website addresses allowed to use the API.
- `GOOGLE_CLIENT_ID`: for Google sign-in, the same one the frontend uses.
- `SEED_DEMO_DATA`: set it to `true` to add the sample providers.

## What the API does

Everything is under `/api/v1`. The full list, with examples you can try, is on the `/docs` page.

- **Accounts:** sign up, log in (with email or Google) and edit your profile. *Built by Stephen.*
- **Admin:** approve new providers before customers can see them. *Built by Stephen.*
- **Catalogue:** categories, services and provider profiles. *Built by Brian.*
- **Bookings:** book a job, then the provider moves it from pending to accepted, in progress and completed. Customers can cancel before work starts. *Built by Rodha.*
- **Reviews and favourites:** rate a finished job and save providers or services for later. *Built by Godwin.*

## Tests

```bash
pytest
```

The tests don't touch a real database or Google. Each one gets a fresh in-memory database and a fake Google login (see [tests/conftest.py](tests/conftest.py)). The build fails if test coverage drops below 80%.

If someone working on the frontend needs a fake API without Python, they can run:

```bash
python scripts/export_openapi.py
npx @stoplight/prism-cli mock openapi.json
```

## Deployment

The API runs on Vercel and the data lives on Supabase. GitHub Actions does the deploying ([deploy.yml](.github/workflows/deploy.yml)):

- A push to `production` runs the tests and makes a preview link.
- A push to `main` runs the tests, sets up the Supabase tables, and updates the live API.

What it needs:

- **In Vercel** (Settings → Environment Variables): `DATABASE_URL` (Supabase's Transaction pooler string), `SECRET_KEY`, `GOOGLE_CLIENT_ID`, `CORS_ORIGINS` and `SEED_DEMO_DATA=true`.
- **In GitHub** (Settings → Secrets and variables → Actions): `VERCEL_TOKEN`, `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID` and `DATABASE_URL`.

## Team

- **Stephen:** sign up, login, Google sign-in, roles, accounts and admin approval
- **Brian** (scrum master): database and ERD, categories, services and providers
- **Rodha:** API examples, test helpers and bookings
- **Godwin:** project setup, reviews, favourites and deployment
