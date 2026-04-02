from __future__ import annotations

import hashlib
import hmac
import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field


PROJECT_ROOT = Path(__file__).resolve().parent
SRC_DIR = PROJECT_ROOT / "src"
STATIC_DIR = PROJECT_ROOT / "static"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from agent_runtime import StudyCoachAgent  # noqa: E402
from config import (  # noqa: E402
    get_access_password,
    get_model_name,
    get_session_secret,
    is_access_protection_enabled,
    should_use_secure_cookie,
)


SESSION_COOKIE_NAME = "pal_session"
SESSION_MARKER = "pocket-agent-lab-auth"
SESSION_MAX_AGE = 60 * 60 * 24 * 14


class LoginRequest(BaseModel):
    password: str = Field(min_length=1, max_length=256)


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


class AuthStatusResponse(BaseModel):
    enabled: bool
    authenticated: bool


def _auth_enabled() -> bool:
    return is_access_protection_enabled()


def _create_session_token(secret: str) -> str:
    signature = hmac.new(
        secret.encode("utf-8"),
        SESSION_MARKER.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return f"{SESSION_MARKER}.{signature}"


def _is_session_valid(token: str | None, secret: str | None) -> bool:
    if not token or not secret:
        return False
    expected = _create_session_token(secret)
    return hmac.compare_digest(token, expected)


def _is_authenticated(request: Request) -> bool:
    if not _auth_enabled():
        return True
    return _is_session_valid(
        request.cookies.get(SESSION_COOKIE_NAME),
        get_session_secret(),
    )


def _raise_auth_error(message: str, code: str = "auth_required") -> None:
    raise HTTPException(
        status_code=401,
        detail={
            "code": code,
            "message": message,
        },
    )


def _require_authorized(request: Request) -> None:
    if _is_authenticated(request):
        return
    _raise_auth_error("Access password required.", code="auth_required")


def _set_auth_cookie(response: Response) -> None:
    secret = get_session_secret()
    if not secret:
        return
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=_create_session_token(secret),
        httponly=True,
        samesite="lax",
        secure=should_use_secure_cookie(),
        max_age=SESSION_MAX_AGE,
    )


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
def health() -> dict[str, object]:
    return {
        "status": "ok",
        "model": get_model_name(),
        "mode": "mobile-web",
        "auth_enabled": _auth_enabled(),
    }


@app.get("/api/auth/status", response_model=AuthStatusResponse)
def auth_status(request: Request) -> AuthStatusResponse:
    return AuthStatusResponse(
        enabled=_auth_enabled(),
        authenticated=_is_authenticated(request),
    )


@app.post("/api/auth/login", response_model=AuthStatusResponse)
def auth_login(payload: LoginRequest, response: Response) -> AuthStatusResponse:
    if not _auth_enabled():
        return AuthStatusResponse(enabled=False, authenticated=True)

    password = get_access_password()
    if password is None or not hmac.compare_digest(payload.password, password):
        _raise_auth_error("Incorrect access password.", code="invalid_password")

    _set_auth_cookie(response)
    return AuthStatusResponse(enabled=True, authenticated=True)


@app.post("/api/auth/logout", response_model=AuthStatusResponse)
def auth_logout(response: Response) -> AuthStatusResponse:
    response.delete_cookie(key=SESSION_COOKIE_NAME)
    return AuthStatusResponse(
        enabled=_auth_enabled(),
        authenticated=False,
    )


@app.post("/api/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, request: Request) -> ChatResponse:
    _require_authorized(request)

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
