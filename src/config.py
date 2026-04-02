from __future__ import annotations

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


def create_client() -> OpenAI:
    load_environment()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Missing OPENAI_API_KEY. Copy .env.example to .env and fill in your key, "
            "or set the environment variable before running the demos."
        )
    return OpenAI(api_key=api_key)
