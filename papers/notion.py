"""Notion API: create pages in a database."""

import requests

from papers.config import notion_api_key, notion_database_id

NOTION_API_VERSION = "2022-06-28"
PAGES_URL = "https://api.notion.com/v1/pages"


def _headers() -> dict:
    return {
        "Authorization": f"Bearer {notion_api_key()}",
        "Content-Type": "application/json",
        "Notion-Version": NOTION_API_VERSION,
    }


def _text_block(heading: str, content: str) -> list[dict]:
    return [
        {
            "object": "block",
            "type": "heading_2",
            "heading_2": {
                "rich_text": [{"type": "text", "text": {"content": heading}}]
            },
        },
        {
            "object": "block",
            "type": "paragraph",
            "paragraph": {
                "rich_text": [{"type": "text", "text": {"content": content}}]
            },
        },
    ]


def create_page(metadata: dict, analysis: dict) -> str:
    """Create a Notion page with paper metadata and AI analysis.

    Returns the URL of the created page.
    """
    authors_str = ", ".join(metadata["authors"])

    payload = {
        "parent": {"database_id": notion_database_id()},
        "properties": {
            "Name": {
                "title": [{"type": "text", "text": {"content": metadata["title"]}}]
            },
            "Author": {
                "rich_text": [{"type": "text", "text": {"content": authors_str}}]
            },
            "URL": {"url": metadata["pdf_url"]},
        },
        "children": [
            *_text_block("Abstract", metadata["abstract"]),
            *_text_block("TL;DR", analysis["tldr"]),
            *_text_block("Key Findings", analysis["key_findings"]),
            *_text_block("Methodology", analysis["methodology"]),
        ],
    }

    if metadata["date"]:
        payload["properties"]["Date"] = {"date": {"start": metadata["date"]}}

    resp = requests.post(PAGES_URL, headers=_headers(), json=payload, timeout=15)

    if not resp.ok:
        raise RuntimeError(f"Notion API error {resp.status_code}: {resp.text}")

    return resp.json()["url"]
