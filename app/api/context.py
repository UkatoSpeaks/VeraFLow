from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from app.models.context import (
    ContextAcceptedResponse,
    ContextRequest,
    ContextStaleResponse,
)
from app.storage.context_store import ContextStore


router = APIRouter(prefix="/v1", tags=["context"])

context_store = ContextStore()


def utc_now() -> str:
    """
    Return the current UTC time in ISO-8601 format.
    """
    return (
        datetime.now(timezone.utc)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z")
    )


@router.post(
    "/context",
    response_model=(
        ContextAcceptedResponse | ContextStaleResponse
    ),
)
async def push_context(body: ContextRequest):
    """
    Receive and persist a category, merchant, customer,
    or trigger context from the judge.
    """

    accepted, stored_context = context_store.upsert(
        scope=body.scope,
        context_id=body.context_id,
        version=body.version,
        payload=body.payload,
        delivered_at=body.delivered_at,
    )

    if not accepted:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "accepted": False,
                "reason": "stale_version",
                "current_version": stored_context.version,
            },
        )

    return ContextAcceptedResponse(
        accepted=True,
        ack_id=f"ack_{body.context_id}_v{body.version}",
        stored_at=utc_now(),
    )