"""arXiv API: fetch paper metadata and download PDFs."""

import re
import xml.etree.ElementTree as ET

import requests

ARXIV_API_URL = "https://export.arxiv.org/api/query"
ARXIV_PDF_URL = "https://arxiv.org/pdf/{paper_id}.pdf"
ATOM_NS = "{http://www.w3.org/2005/Atom}"

# Matches arXiv IDs in URLs like:
#   https://arxiv.org/abs/2301.08745
#   https://arxiv.org/abs/2301.08745v2
#   https://arxiv.org/pdf/2301.08745
_ARXIV_URL_RE = re.compile(r"arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5}(?:v\d+)?)")


def parse_arxiv_url(url: str) -> str:
    """Extract arXiv paper ID from a URL.

    Accepts URLs like https://arxiv.org/abs/2301.08745 or /pdf/ variants.
    Strips version suffixes (v1, v2, ...) to get the base ID.
    """
    match = _ARXIV_URL_RE.search(url)
    if not match:
        raise ValueError(f"Could not parse arXiv ID from URL: {url}")
    paper_id = match.group(1)
    # Strip version suffix so we always fetch the latest
    return re.sub(r"v\d+$", "", paper_id)


def fetch_metadata(paper_id: str) -> dict:
    """Fetch paper metadata from the arXiv Atom API.

    Returns a dict with keys: paper_id, title, authors, date, abstract, pdf_url.
    """
    resp = requests.get(ARXIV_API_URL, params={"id_list": paper_id}, timeout=15)
    resp.raise_for_status()

    root = ET.fromstring(resp.text)
    entry = root.find(f"{ATOM_NS}entry")
    if entry is None:
        raise RuntimeError(f"No results found for arXiv ID: {paper_id}")

    # The API returns an entry even for invalid IDs, but with an
    # <arxiv:comment> or an id that doesn't match. Check for a real title.
    title = entry.findtext(f"{ATOM_NS}title")
    if not title or title.strip() == "":
        raise RuntimeError(f"No results found for arXiv ID: {paper_id}")

    authors = [
        name.text
        for author in entry.findall(f"{ATOM_NS}author")
        if (name := author.find(f"{ATOM_NS}name")) is not None and name.text
    ]

    date = entry.findtext(f"{ATOM_NS}published", "")
    abstract = entry.findtext(f"{ATOM_NS}summary", "")

    return {
        "paper_id": paper_id,
        "title": " ".join(title.split()),
        "authors": authors,
        "date": date.split("T")[0] if date else "",
        "abstract": " ".join(abstract.split()),
        "pdf_url": ARXIV_PDF_URL.format(paper_id=paper_id),
    }


def download_pdf(paper_id: str) -> bytes:
    """Download the PDF for a given arXiv paper ID."""
    url = ARXIV_PDF_URL.format(paper_id=paper_id)
    resp = requests.get(url, timeout=60)
    resp.raise_for_status()

    if "application/pdf" not in resp.headers.get("content-type", ""):
        raise RuntimeError(f"Expected PDF but got: {resp.headers.get('content-type')}")

    return resp.content
