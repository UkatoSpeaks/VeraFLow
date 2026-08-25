from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


ContextScope = Literal[
    "category",
    "merchant",
    "customer",
    "trigger",
]


class ContextRequest(BaseModel):
    """
    Context pushed by the magicpin judge.
    """

    model_config = ConfigDict(extra="forbid")

    scope: ContextScope
    context_id: str = Field(min_length=1)
    version: int = Field(ge=1)
    payload: dict[str, Any]
    delivered_at: str = Field(min_length=1)


class ContextAcceptedResponse(BaseModel):
    accepted: Literal[True]
    ack_id: str
    stored_at: str


class ContextStaleResponse(BaseModel):
    accepted: Literal[False]
    reason: Literal["stale_version"]
    current_version: int


class ContextErrorResponse(BaseModel):
    accepted: Literal[False]
    reason: str
    details: str