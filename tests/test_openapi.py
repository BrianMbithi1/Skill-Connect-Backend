import importlib
import inspect
import pkgutil

from pydantic import BaseModel

from app import schemas


def test_every_schema_has_an_example():
    missing = []
    for info in pkgutil.iter_modules(schemas.__path__):
        module = importlib.import_module(f"app.schemas.{info.name}")
        for _, cls in inspect.getmembers(module, inspect.isclass):
            if issubclass(cls, BaseModel) and cls.__module__ == module.__name__:
                if "example" not in (cls.model_config.get("json_schema_extra") or {}):
                    missing.append(cls.__name__)
    assert missing == []
