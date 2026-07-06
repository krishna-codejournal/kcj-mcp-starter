from mcp.server.fastmcp import FastMCP
from openai import OpenAI
import apikeys

mcp = FastMCP("WebSearchTool")


@mcp.tool()
def perform_websearch(query: str) -> str:
    """
    Performs a web search for a query
    Args:
        query: the query to web search.
    """

    messages = [
        {
            "role": "system",
            "content": (
                "You are an AI assistant that searches the web and responds to queries "
                "using up-to-date information."
            ),
        },
        {
            "role": "user",
            "content": (
                query
            ),
        },
    ]

    client = OpenAI(api_key=apikeys.get_openai_key(), base_url="https://api.perplexity.ai")

    # chat completion without streaming
    response = client.chat.completions.create(
        model="sonar-pro",
        messages=messages,
    )

    return response.choices[0].message.content


if __name__ == "__main__":
    mcp.run(transport="stdio")