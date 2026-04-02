from __future__ import annotations

import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field


PROJECT_ROOT = Path(__file__).resolve().parent
SRC_DIR = PROJECT_ROOT / "src"
STATIC_DIR = PROJECT_ROOT / "static"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from agent_runtime import StudyCoachAgent  # noqa: E402
from config import get_model_name  # noqa: E402


class ChatHistoryItem(BaseModel):
    role: str = Field(pattern="^(user|assistant)$")
    content: str = Field(min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    history: list[ChatHistoryItem] = Field(default_factory=list)


class ToolEventResponse(BaseModel):
    name: str
    arguments: dict[str, object]
    output: str
    status: str


class ChatResponse(BaseModel):
    reply: str
    rounds: int
    model: str
    tool_events: list[ToolEventResponse]


app = FastAPI(
    title="Pocket Agent Lab",
    description="Mobile-first web frontend for learning OpenAI agent basics.",
    version="0.1.0",
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def read_index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/manifest.webmanifest", include_in_schema=False)
def read_manifest() -> FileResponse:
    return FileResponse(STATIC_DIR / "manifest.webmanifest", media_type="application/manifest+json")


@app.get("/sw.js", include_in_schema=False)
def read_service_worker() -> FileResponse:
    return FileResponse(STATIC_DIR / "sw.js", media_type="application/javascript")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "model": get_model_name(),
        "mode": "mobile-web",
    }


@app.post("/api/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    sanitized_history = [
        {
            "role": item.role,
            "content": item.content.strip(),
        }
        for item in payload.history
        if item.content.strip()
    ][-12:]

    try:
        agent = StudyCoachAgent()
        result = agent.run_turn(payload.message.strip(), history=sanitized_history)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    tool_events = [
        ToolEventResponse(
            name=event.name,
            arguments=event.arguments,
            output=event.output,
            status=event.status,
        )
        for event in result.tool_events
    ]
    return ChatResponse(
        reply=result.reply,
        rounds=result.rounds,
        model=agent.model,
        tool_events=tool_events,
    )
