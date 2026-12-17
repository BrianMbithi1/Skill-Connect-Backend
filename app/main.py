from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, SessionLocal, engine
from app.routers import admin, auth, auth_google, bookings, categories, favourites, providers, reviews, services, users
from app.seed import run_seed


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        run_seed(db)
    yield


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description=(
        "SkillConnect connects people with verified mechanics, plumbers and electricians.\n\n"
        "**Log in:** click *Authorize* and enter your email and password, or call "
        "`POST /api/v1/auth/token`, then send `Authorization: Bearer <token>`."
    ),
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for module in (admin, auth, auth_google, bookings, categories, favourites, providers, reviews, services, users):
    app.include_router(module.router, prefix=settings.api_prefix)


@app.get("/health", tags=["health"], summary="Is the API running?")
def health():
    return {"status": "ok"}
