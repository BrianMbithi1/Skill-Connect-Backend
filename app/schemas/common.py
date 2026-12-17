# ─────────────────────────────────────────────────────────────────────────────
# ISSUE B3 · Agree what the API sends and receives · OWNER Rodha
# Helpers every schema file uses, so /docs always shows a realistic example.
#
#   class ServiceOut(BaseModel):
#       model_config = example({"id": 1, "name": "Unclog drain", ...})
#
# `from_attributes=True` lets FastAPI turn a database object straight into the schema.
# ─────────────────────────────────────────────────────────────────────────────
from pydantic import BaseModel, ConfigDict


def example(data: dict) -> ConfigDict:
    return ConfigDict(from_attributes=True, json_schema_extra={"example": data})


class Message(BaseModel):
    """The shape of every error the API returns: {"detail": "..."}"""

    model_config = example({"detail": "Service not found"})

    detail: str
