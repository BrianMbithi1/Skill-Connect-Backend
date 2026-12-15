import importlib
import pkgutil
from contextlib import asynccontextmanager
from types import ModuleType

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import routers as routers_package
from app.config import settings
from app.database import Base, SessionLocal, engine


def _optional_module(name: str) -> ModuleType | None:
    """Import app.<name> if that file exists yet; return None if it doesn't."""
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError as error:
        if error.name == name:  # the module itself is missing → fine
            return None
        raise  # something inside it is broken → show the real error


def _router_modules() -> list[ModuleType]:
    modules = [
        importlib.import_module(f"{routers_package.__name__}.{info.name}")
        for info in pkgutil.iter_modules(routers_package.__path__)
    ]
    return [m for m in modules if hasattr(m, "router")]


@asynccontextmanager
async def lifespan(_: FastAPI):
    _optional_module("app.models")  # registers every table on Base.metadata
    Base.metadata.create_all(bind=engine)
    seed = _optional_module("app.seed")
    run_seed = getattr(seed, "run_seed", None)  # the file may exist but still be empty
    if run_seed is not None:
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

for module in _router_modules():
    app.include_router(module.router, prefix=settings.api_prefix)


@app.get("/health", tags=["health"], summary="Is the API running?")
def health():
    return {"status": "ok"}
