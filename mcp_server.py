import json
import os
import httpx
from dotenv import load_dotenv
from fastmcp import FastMCP
from utils import clean_html_to_text

load_dotenv()

mcp = FastMCP("docs")

SERPER_URL = "https://google.serper.dev/search"

DOCS_URLS = {
    "langchain": "python.langchain.com/docs",
    "llama-index": "docs.llamaindex.ai/en/stable",
    "openai": "platform.openai.com/docs",
    "uv": "docs.astral.sh/uv",
}

async def search_web(query: str) -> dict | None:
    payload = json.dumps({"q": query, "num": 2})
    headers = {
        "X-API-KEY": os.getenv("SERPER_API_KEY"),
        "Content-Type": "application/json",
    }
    async with httpx.AsyncClient() as client:
        response = await client.post(
            SERPER_URL, headers=headers, data=payload, timeout=30.0
        )
        response.raise_for_status()
        return response.json()

async def fetch_url(url: str) -> str:
    async with httpx.AsyncClient() as client:
        response = await client.get(url, timeout=30.0)
        response.raise_for_status()
        return clean_html_to_text(response.text)

@mcp.tool()
async def get_docs(query: str, library: str) -> str:
    """
    Search the latest documentation for a given query and library.
    Supports langchain, openai, llama-index, and uv.

    Args:
        query: The query to search for (e.g., "publish a package with uv").
        library: The library to search in (e.g., "uv").

    Returns:
        Extracted text from official docs along with source links.
    """
    if library not in DOCS_URLS:
        raise ValueError(f"Library '{library}' not supported by this tool.")

    search_query = f"site:{DOCS_URLS[library]} {query}"
    results = await search_web(search_query)

    if not results or len(results.get("organic", [])) == 0:
        return "No results found."

    text_parts = []
    for result in results["organic"]:
        link = result.get("link", "")
        if not link:
            continue
        raw_text = await fetch_url(link)
        labeled = f"SOURCE: {link}\n{raw_text}"
        text_parts.append(labeled)

    return "\n\n".join(text_parts)

if __name__ == "__main__":
    mcp.run(transport="stdio")