
from unittest.mock import patch

from src.mcp_server.server import (
    send_message_tool,
    whatsapp_client
)


def test_send_message_tool():
    fake_result = {
        "messaging_product": "whatsapp",
        "messages": [
            {"id": "wamid.MOCK123"}
        ]
    }

    with patch.object(
        whatsapp_client,
        "send_text_message",
        return_value=fake_result
    ) as mock_send:

        result = send_message_tool(
            recipient="923001234567",
            message="Hello from MCP!",
            preview_url=False
        )

        mock_send.assert_called_once_with(
            recipient="923001234567",
            message="Hello from MCP!",
            preview_url=False
        )

        assert result == fake_result

        print("MCP send_message tool test passed!")
        print("Mock response:", result)


if __name__ == "__main__":
    test_send_message_tool()
