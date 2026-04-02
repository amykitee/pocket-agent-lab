from __future__ import annotations

import hashlib
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = PROJECT_ROOT / ".env"
DEFAULT_MODEL = "gpt-5.4-mini"


def load_environment() -> None:
    if ENV_FILE.exists():
        load_dotenv(ENV_FILE)
    else:
        load_dotenv()


def get_model_name() -> str:
    load_environment()
    return os.getenv("OPENAI_MODEL", DEFAULT_MODEL)


def get_access_password() -> str | None:
    load_environment()
    password = os.getenv("APP_ACCESS_PASSWORD", "").strip()
    return password or None


def is_access_protection_enabled() -> bool:
    return get_access_password() is not None


def get_session_secret() -> str | None:
    load_environment()
    password = get_access_password()
    if password is None:
        return None

    explicit_secret = os.getenv("APP_SESSION_SECRET", "").strip()
    if explicit_secret:
        return explicit_secret

    api_key = os.getenv("OPENAI_API_KEY", "")
    digest = hashlib.sha256(f"{api_key}:{password}".encode("utf-8")).hexdigest()
    return digest


def should_use_secure_cookie() -> bool:
    load_environment()
    value = os.getenv("APP_COOKIE_SECURE", "0").strip().lower()
    return value in {"1", "true", "yes", "on"}


def create_client() -> OpenAI:
    load_environment()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Missing OPENAI_API_KEY. Copy .env.example to .env and fill in your key, "
            "or set the environment variable before running the demos."
        )
    return OpenAI(api_key=api_key)
