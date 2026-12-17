# ─────────────────────────────────────────────────────────────────────────────
# ISSUE B3 · Agree what the API sends and receives · OWNER Rodha
# Fails if anyone adds a schema without an example, so /docs stays useful.
# ─────────────────────────────────────────────────────────────────────────────
import importlib
import inspect
import pkgutil

from pydantic import BaseModel

from app import schemas


def all_schema_classes():
    for info in pkgutil.iter_modules(schemas.__path__):
        module = importlib.import_module(f"app.schemas.{info.name}")
        for _, cls in inspect.getmembers(module, inspect.isclass):
            if issubclass(cls, BaseModel) and cls.__module__ == module.__name__:
                yield cls


def test_every_schema_has_an_example():
    missing = [c.__name__ for c in all_schema_classes() if "example" not in (c.model_config.get("json_schema_extra") or {})]
    assert missing == [], f"Add example(...) to: {missing}"


def test_openapi_can_be_exported(client):
    spec = client.get("/openapi.json").json()
    assert spec["info"]["title"] == "SkillConnect API"
