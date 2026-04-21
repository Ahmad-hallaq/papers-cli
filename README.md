# papers-cli

A command-line tool that turns an arXiv URL into a structured Notion page in one command. It fetches paper metadata from arXiv, downloads the PDF, analyzes it with Gemini, and writes a page with title, authors, date, abstract, TL;DR, key findings, and methodology.

## Prerequisites

- Python 3.10+
- A [Google Gemini API key](https://aistudio.google.com/apikey)
- A [Notion integration token](https://www.notion.so/my-integrations) and a database to write to

## Setup

### 1. Clone and install

```bash
git clone https://github.com/YOUR_USERNAME/papers-cli.git
cd papers-cli
pip install -e .
```

Or with conda:

```bash
conda create -n papers-cli python=3.11
conda activate papers-cli
pip install -e .
```

### 2. Configure environment variables

Copy the example and fill in your keys:

```bash
cp .env.example .env
```

`.env`:

```
GEMINI_API_KEY=your_gemini_api_key
NOTION_API_KEY=secret_your_notion_integration_token
NOTION_DATABASE_ID=your_notion_database_id
```

You can also export these directly in your shell instead of using `.env`.

### 3. Notion database setup

Your Notion database needs the following properties:

| Property | Type   |
|----------|--------|
| Name     | Title  |
| Author   | Text   |
| Date     | Date   |
| URL      | URL    |

Make sure your Notion integration has access to the database: open the database page in Notion → ··· menu → **Connections** → add your integration.

## Usage

```bash
papers add <arxiv_url>
```

### Examples

```bash
papers add https://arxiv.org/abs/2301.08745
papers add https://arxiv.org/abs/2406.04244v2
papers add https://arxiv.org/pdf/1706.03762
```

### Example output

```
Processing: https://arxiv.org/abs/2301.08745
Paper ID: 2301.08745
Title: Scaling Laws for Neural Language Models
Downloaded PDF (1043291 bytes)
Analyzing with Gemini...
Analysis complete.
Notion page created: https://www.notion.so/...
```

## How it works

1. **arXiv** — Parses the paper ID from the URL and fetches title, authors, date, and abstract from the arXiv Atom API.
2. **PDF download** — Downloads the PDF directly from arXiv.
3. **Gemini analysis** — Sends the PDF to Gemini 2.5 Flash and extracts a TL;DR, key findings, and methodology as structured JSON.
4. **Notion** — Creates a page in your database with all metadata as properties and the analysis sections in the page body.
