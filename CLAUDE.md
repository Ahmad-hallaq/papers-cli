# papers-cli

A CLI tool for managing research papers. Fetches metadata from arXiv, analyzes PDFs with Gemini, and stores structured notes in Notion.

## Architecture

```
papers/
  __init__.py       - Package init
  cli.py            - CLI entry point (argparse)
  arxiv.py          - arXiv API: fetch metadata + download PDF
  gemini.py         - Gemini API: analyze PDF → TL;DR, findings, methodology
  notion.py         - Notion API: create pages in database
  config.py         - Configuration and env var loading
```

## Tech Stack

- **Python 3.10+** (no framework, just stdlib + minimal deps)
- **arXiv API** - REST XML API for paper metadata
- **Gemini API** - `google-genai` SDK for PDF analysis
- **Notion API** - REST API via `requests`
- **Dependencies**: `requests`, `google-genai`

## Key Design Decisions

- Use `argparse` for CLI (no click/typer to keep deps minimal)
- Talk to Notion API directly with `requests` (no SDK needed)
- Store API keys via environment variables: `GEMINI_API_KEY`, `NOTION_API_KEY`, `NOTION_DATABASE_ID`
- arXiv API is unauthenticated, no key needed

## Commands

- `papers add <arxiv_url>` - Full pipeline: fetch metadata → download PDF → analyze → create Notion page

## Development

```bash
pip install -e .
```

## Environment Variables

- `GEMINI_API_KEY` - Google Gemini API key
- `NOTION_API_KEY` - Notion integration token
- `NOTION_DATABASE_ID` - Target Notion database ID
