import asyncio
import json
import os
import re
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse

import httpx
from dotenv import load_dotenv
from fastmcp import FastMCP

from utils import clean_html_to_text

load_dotenv()
mcp = FastMCP("docs")

SERPER_URL = "https://google.serper.dev/search"
CUSTOM_FILE = Path(__file__).with_name("libraries.json")
DOCS_URLS = {
    "langchain": "docs.langchain.com/oss/python",
    "llama-index": "developers.llamaindex.ai/python",
    "openai": "developers.openai.com",
    "uv": "docs.astral.sh/uv",
    "fastmcp": "gofastmcp.com",
    "fastapi": "fastapi.tiangolo.com",
    "python": "docs.python.org/3",
}
MAX_CHARS = 8000  # per page, so one answer can't flood the model
CACHE_TTL = 3600
_cache: dict[str, tuple[float, str]] = {}


def libraries() -> dict[str, str]:
    custom = json.loads(CUSTOM_FILE.read_text()) if CUSTOM_FILE.exists() else {}
    return {**DOCS_URLS, **custom}


def add_library(name: str, docs_url: str) -> None:
    name = name.strip().lower()
    site = re.sub(r"^https?://", "", docs_url.strip()).rstrip("/")
    if not name or not re.fullmatch(r"[\w-]+(\.[\w-]+)+(/[\w./-]*)?", site):
        raise ValueError("Enter a name and a docs address like docs.pydantic.dev")
    custom = json.loads(CUSTOM_FILE.read_text()) if CUSTOM_FILE.exists() else {}
    custom[name] = site
    CUSTOM_FILE.write_text(json.dumps(custom, indent=2))


def is_allowed(url: str) -> bool:
    """Only fetch pages on registered documentation hosts."""
    parsed = urlparse(url)
    hosts = {site.split("/")[0] for site in libraries().values()}
    return parsed.scheme == "https" and parsed.hostname in hosts


async def fetch(client: httpx.AsyncClient, url: str) -> str:
    cached = _cache.get(url)
    if cached and time.time() - cached[0] < CACHE_TTL:
        return cached[1]
    target = url
    for _ in range(5):  # follow redirects, checking every hop
        if not is_allowed(target):
            raise ValueError(f"Not a registered docs address: {target}")
        response = await client.get(target)
        if not response.is_redirect:
            break
        target = urljoin(target, response.headers["location"])
    response.raise_for_status()
    text = clean_html_to_text(response.text)[:MAX_CHARS]
    if text:
        _cache[url] = (time.time(), text)
    return text


async def search(query: str, library: str, limit: int) -> list[dict]:
    sites = libraries()
    if library not in sites:
        raise ValueError(f"Unknown library '{library}'. Try: {', '.join(sites)}")
    key = os.getenv("SERPER_API_KEY")
    if not key:
        raise ValueError("SERPER_API_KEY is missing. Add it to your .env file.")
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            SERPER_URL,
            headers={"X-API-KEY": key},
            json={"q": f"site:{sites[library]} {query}", "num": limit},
        )
        response.raise_for_status()
        return response.json().get("organic", [])[:limit]


@mcp.tool()
async def get_docs(query: str, library: str, max_results: int = 3) -> str:
    """Search official documentation and return page text with sources.

    Args:
        query: What to search for, e.g. "publish a package".
        library: A name returned by list_libraries, e.g. "uv".
        max_results: Number of pages to read (1-5).
    """
    results = await search(query, library, max(1, min(max_results, 5)))
    results = [r for r in results if r.get("link")]
    if not results:
        return "No results found."
    async with httpx.AsyncClient(timeout=30) as client:
        pages = await asyncio.gather(
            *(fetch(client, r["link"]) for r in results), return_exceptions=True
        )
    parts = []
    for result, page in zip(results, pages):
        if isinstance(page, BaseException) or not page:
            page = f"(Page unreadable. Search snippet) {result.get('snippet', '')}"
        parts.append(f"SOURCE: {result['link']}\n{page}")
    return "\n\n".join(parts)


@mcp.tool()
async def fetch_page(url: str) -> str:
    """Read one page from a registered documentation site."""
    async with httpx.AsyncClient(timeout=30) as client:
        return f"SOURCE: {url}\n{await fetch(client, url)}"


@mcp.tool()
def list_libraries() -> dict[str, str]:
    """List the searchable libraries and their documentation sites."""
    return libraries()


@mcp.prompt()
def explain_with_docs(topic: str, library: str) -> str:
    """Explain a topic using only official docs."""
    return (
        f"Use get_docs to research '{topic}' in {library}. Explain it with a "
        "short code example and cite every SOURCE URL."
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
