# Documentation Search MCP Server (Python)

An end-to-end **Model Context Protocol (MCP)** server built with **Python** and **FastMCP**. It solves a common AI limitation—outdated library knowledge—by searching official documentation via Google (**Serper API**), scraping and cleaning web pages with **Trafilatura**, and returning clean, source-attributed text to **Claude Desktop** or a custom **Groq-powered Python client**.

---

## Features

- **FastMCP Server (`stdio` transport):** Exposes a `get_docs(query, library)` tool for AI agents.
- **Official Docs Filtering:** Uses Google `site:` filters via Serper API so results only come from official documentation.
- **Clean HTML Extraction:** Strips ads, scripts, and boilerplate using `trafilatura`.
- **Custom Python Client:** Connects to the MCP server locally and summarizes scraped docs using the Groq API.
- **Source Attribution:** Appends `SOURCE: <url>` labels to extracted content for verification.
- **Debugging Ready:** Tested with the official MCP Inspector (`npx @modelcontextprotocol/inspector`).

### Supported Libraries (Default)
- `langchain` — `docs.langchain.com/oss/python`
- `llama-index` — `developers.llamaindex.ai/python`
- `openai` — `developers.openai.com`
- `uv` — `docs.astral.sh/uv`

*(You can add more by extending `DOCS_URLS` in `mcp_server.py`.)*

---

## Tech Stack

- **Python 3.10+**
- **`uv`** — Fast Python package & environment manager
- **FastMCP** — MCP server framework
- **httpx** — Async HTTP client
- **Trafilatura** — Web page text extraction
- **Serper API** — Google Search API
- **Groq API** — Fast LLM inference for the Python client
- **python-dotenv** — Environment variable management

---

## Project Structure

```text
mcp-server-python/
├── .env                # API keys (do not commit to Git)
├── mcp_server.py       # FastMCP server with the get_docs tool
├── client.py           # Local Python MCP client using Groq
├── utils.py            # HTML cleaning and Groq LLM helpers
├── pyproject.toml      # Project configuration and dependencies
└── README.md           # Project documentation

## Web UI (DocPilot)

```bash
cp .env.example .env   # add your keys
uv add streamlit
uv run streamlit run app.py
```

- Chat with sources, answer styles, page count and chat download.
- Add your own docs sites from the sidebar.
- Extra MCP tools: `fetch_page`, `list_libraries`, and the `explain_with_docs` prompt.
- Also built in: `fastmcp`, `fastapi` and `python` docs, parallel fetching, 1-hour cache.

[![M8ven Score](https://m8ven.ai/badge/mcp/aneela-fatima-mcp-server-maq8zf?v=75fe4bba0f53f383fb9882a4a360fc54)](https://m8ven.ai/mcp/aneela-fatima-mcp-server-maq8zf?s=readme)
