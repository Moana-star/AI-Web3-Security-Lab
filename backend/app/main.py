"""Small API-security example for local learning and assessment."""
import os
import secrets
from typing import Annotated
from fastapi import Depends, FastAPI, Header, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI(title="Security Lab API", version="0.1.0")
API_KEY = os.getenv("APP_API_KEY", "change-this-local-demo-key")


def require_api_key(supplied_key: Annotated[str | None, Header(alias="X-API-Key")] = None) -> None:
    if not supplied_key or not secrets.compare_digest(supplied_key, API_KEY):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="A valid API key is required.")


class AnalysisRequest(BaseModel):
    target: str = Field(min_length=1, max_length=120, pattern=r"^[a-zA-Z0-9._-]+$")
    context: str = Field(default="", max_length=500)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "security-lab-api"}


@app.post("/v1/analyze", dependencies=[Depends(require_api_key)])
def analyze(payload: AnalysisRequest) -> dict[str, str]:
    return {"target": payload.target, "status": "accepted", "message": "Input validated. No network activity was performed."}
