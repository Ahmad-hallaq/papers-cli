"""CLI entry point for papers-cli."""

import argparse
import json
import os
import sys
import tempfile

import requests

from papers.arxiv import parse_arxiv_url, fetch_metadata, download_pdf
from papers.gemini import analyze_pdf
from papers.notion import create_page


def cmd_add(url: str) -> None:
    """Full pipeline: fetch metadata, analyze PDF, create Notion page."""
    print(f"Processing: {url}")

    try:
        paper_id = parse_arxiv_url(url)
    except ValueError as e:
        sys.exit(f"Error: {e}")

    print(f"Paper ID: {paper_id}")

    try:
        metadata = fetch_metadata(paper_id)
    except requests.exceptions.Timeout:
        sys.exit("Error: Timed out fetching metadata from arXiv.")
    except requests.exceptions.ConnectionError:
        sys.exit("Error: Could not connect to arXiv. Check your internet connection.")
    except requests.exceptions.RequestException as e:
        sys.exit(f"Error: arXiv request failed: {e}")
    except RuntimeError as e:
        sys.exit(f"Error: {e}")

    print(f"Title: {metadata['title']}")

    try:
        pdf_bytes = download_pdf(paper_id)
    except requests.exceptions.Timeout:
        sys.exit("Error: Timed out downloading PDF from arXiv.")
    except requests.exceptions.ConnectionError:
        sys.exit("Error: Could not connect to arXiv. Check your internet connection.")
    except requests.exceptions.RequestException as e:
        sys.exit(f"Error: PDF download failed: {e}")
    except RuntimeError as e:
        sys.exit(f"Error: {e}")

    print(f"Downloaded PDF ({len(pdf_bytes)} bytes)")

    pdf_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
            f.write(pdf_bytes)
            pdf_path = f.name

        print("Analyzing with Gemini...")
        try:
            analysis = analyze_pdf(pdf_path)
        except json.JSONDecodeError:
            sys.exit("Error: Gemini returned an unexpected response (not valid JSON).")
        except RuntimeError as e:
            sys.exit(f"Error: Gemini analysis failed: {e}")
        except Exception as e:
            sys.exit(f"Error: Gemini request failed: {e}")

        print("Analysis complete.")

        try:
            page_url = create_page(metadata, analysis)
        except requests.exceptions.Timeout:
            sys.exit("Error: Timed out connecting to Notion API.")
        except requests.exceptions.ConnectionError:
            sys.exit("Error: Could not connect to Notion. Check your internet connection.")
        except requests.exceptions.RequestException as e:
            sys.exit(f"Error: Notion request failed: {e}")
        except RuntimeError as e:
            sys.exit(f"Error: {e}")

        print(f"Notion page created: {page_url}")
    finally:
        if pdf_path and os.path.exists(pdf_path):
            os.unlink(pdf_path)


def main():
    parser = argparse.ArgumentParser(
        prog="papers",
        description="Manage research papers from the command line.",
    )
    sub = parser.add_subparsers(dest="command")

    add_parser = sub.add_parser("add", help="Add a paper from an arXiv URL")
    add_parser.add_argument("url", help="arXiv paper URL")

    args = parser.parse_args()

    if args.command == "add":
        cmd_add(args.url)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
