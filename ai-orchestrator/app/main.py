from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Literal, Optional

app = FastAPI(title="AI Orchestrator", version="0.1.0")


class GenerateRequest(BaseModel):
    unit_id: str
    topic_id: Optional[str] = None
    mode: Literal["strict", "derived", "enriched"] = "strict"
    outputs: List[Literal["notes", "quiz", "exam", "slides"]] = ["notes"]


class GenerateResponse(BaseModel):
    artifact_id: str
    preview: dict
    citations: list


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/generate", response_model=GenerateResponse)
def generate(req: GenerateRequest):
    return GenerateResponse(
        artifact_id="placeholder",
        preview={"message": "Orchestrator stub. Implement RAG later."},
        citations=[],
    )