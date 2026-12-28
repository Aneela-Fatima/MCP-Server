import asyncio
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from utils import get_response_from_llm

load_dotenv()

server_params = StdioServerParameters(
    command="uv",
    args=["run", "mcp_server.py"],
    env=None,
)

async def main():
    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            # 1. Verify available tools
            tools_response = await session.list_tools()
            print("Available tools:", [t.name for t in tools_response.tools])

            # 2. Call the get_docs tool
            query = "How to publish a package with uv on GitLab"
            library = "uv"
            res = await session.call_tool(
                "get_docs", arguments={"query": query, "library": library}
            )
            context = res.content[0].text

            # 3. Summarize the scraped docs with Groq LLM
            system_prompt = (
                "Answer ONLY using the provided context. "
                "If information is missing, say you don't know. "
                "Keep every SOURCE line exactly and list sources at the end."
            )
            user_prompt_with_context = f"Query: {query}\n\nContext:\n{context}"

            answer = get_response_from_llm(
                user_prompt=user_prompt_with_context,
                system_prompt=system_prompt,
                model="openai/gpt-oss-20b",  # Or any active model in your Groq dashboard
            )
            print("\nAnswer:\n", answer)

if __name__ == "__main__":
    asyncio.run(main())