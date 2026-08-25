from typing import Any

from pydantic import BaseModel, Field


class CustomerContext(BaseModel):
    customer_id: str
    merchant_id: str
    identity: dict[str, Any] = Field(default_factory=dict)
    relationship: dict[str, Any] = Field(default_factory=dict)
    state: str | None = None
    preferences: dict[str, Any] = Field(default_factory=dict)
    consent: dict[str, Any] = Field(default_factory=dict)