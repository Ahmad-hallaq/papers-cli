"""Gemini API: analyze a PDF and extract structured insights."""

import json
import pathlib

from google import genai
from google.genai import types

from papers.config import gemini_api_key

MODEL = "gemini-2.5-flash"

PROMPT = """\
Analyze this research paper and return a JSON object with exactly three keys:

1. "tldr" – A concise 2-3 sentence summary of what the paper is about and why it matters.
2. "key_findings" – A paragraph summarizing the most important results and conclusions.
3. "methodology" – A paragraph describing the approach, methods, and experimental setup.

Each value must be a clean prose paragraph. Do not use bullet points, lists, or markdown.
Return ONLY the JSON object, no other text.
"""


def analyze_pdf(pdf_path: str) -> dict:
    """Send a PDF to Gemini and extract TL;DR, key findings, and methodology.

    Args:
        pdf_path: Path to the PDF file on disk.

    Returns:
        A dict with keys: tldr, key_findings, methodology.
    """
    pdf_bytes = pathlib.Path(pdf_path).read_bytes()

    client = genai.Client(api_key=gemini_api_key())

    response = client.models.generate_content(
        model=MODEL,
        contents=[
            types.Part.from_bytes(data=pdf_bytes, mime_type="application/pdf"),
            PROMPT,
        ],
    )

    text = response.text.strip()
    # Strip markdown code fences if Gemini wraps the JSON
    if text.startswith("```"):
        text = text.split("\n", 1)[1]
        text = text.rsplit("```", 1)[0].strip()

    result = json.loads(text)

    for key in ("tldr", "key_findings", "methodology"):
        if key not in result:
            raise RuntimeError(f"Gemini response missing expected key: {key}")

    return result
