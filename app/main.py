from fastapi import FastAPI

from app.api.context import router as context_router


app = FastAPI(
    title="VeraFlow",
    description="Deterministic AI message engine for magicpin Vera",
    version="0.1.0",
)

app.include_router(context_router)


@app.get("/v1/healthz")
async def healthz():
    return {
        "status": "ok",
    }


@app.get("/v1/metadata")
async def metadata():
    return {
        "team_name": "VeraFlow",
        "team_members": ["Anurag Chaudhary"],
        "model": "mistral-small-latest",
        "approach": "deterministic signal selection + LLM composition",
        "contact_email": "",
        "version": "0.1.0",
        "submitted_at": "",
    }