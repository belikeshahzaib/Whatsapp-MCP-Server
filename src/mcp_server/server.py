import sys
from pathlib import Path

# Add project root (whatapp_mcp_server) to sys.path BEFORE importing from src
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from mcp.server.mcpserver import MCPServer
from src.database.repository import search_contacts
from src.database.repository import get_messages
from src.database.repository import list_chats

mcp = MCPServer("Whatsapp MCP Server")

# Registering our first tool
@mcp.tool()
def ping() -> str:
    """Check whether the WhatsApp MCP server is running."""
    return "WhatsApp MCP server is running!"


@mcp.tool(name="search_contacts")
def search_contacts_tool(
    query: str,
    limit: int = 20,
    cursor: int | None = None
) -> dict:
    """Search locally stored WhatsApp contacts using pagination."""

    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    if not 1 <= limit <= 100:
        raise ValueError("limit must be between 1 and 100.")

    if cursor is not None and cursor < 1:
        raise ValueError("cursor must be positive.")

    return search_contacts(query, limit, cursor)



@mcp.tool(name="get_messages")
def get_messages_tool(
    chat_id: int,
    limit: int = 20,
    cursor: int | None = None
) -> dict:
    """Retrieve messages from a WhatsApp chat using pagination."""

    if chat_id < 1:
        raise ValueError("chat_id must be positive.")

    if not 1 <= limit <= 100:
        raise ValueError("limit must be between 1 and 100.")

    if cursor is not None and cursor < 1:
        raise ValueError("cursor must be positive.")

    return get_messages(chat_id, limit, cursor)



@mcp.tool(name="list_chats")
def list_chats_tool(
    limit: int = 20,
    cursor: int | None = None
) -> dict:
    """List WhatsApp conversations using cursor pagination."""

    if not 1 <= limit <= 100:
        raise ValueError("limit must be between 1 and 100.")

    if cursor is not None and cursor < 1:
        raise ValueError("cursor must be positive.")

    return list_chats(limit, cursor)


if __name__ == "__main__":
    mcp.run()