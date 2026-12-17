from pydantic import BaseModel, ConfigDict


def example(data: dict, **config) -> ConfigDict:
    # Every schema gets an example so /docs shows realistic data.
    return ConfigDict(from_attributes=True, json_schema_extra={"example": data}, **config)


class Message(BaseModel):
    model_config = example({"detail": "Service not found"})

    detail: str
