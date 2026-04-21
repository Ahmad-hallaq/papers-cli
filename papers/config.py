import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def get_env(name: str) -> str:
    """Get a required environment variable or exit with an error."""
    value = os.environ.get(name)
    if not value:
        raise SystemExit(f"Error: {name} environment variable is not set.")
    return value


def gemini_api_key() -> str:
    return get_env("GEMINI_API_KEY")


def notion_api_key() -> str:
    return get_env("NOTION_API_KEY")


def notion_database_id() -> str:
    return get_env("NOTION_DATABASE_ID")
