
from unittest.mock import patch, Mock

import httpx

from src.whatsapp.client import WhatsAppClient


def test_successful_message():
    client = WhatsAppClient()

    fake_response = Mock()
    fake_response.json.return_value = {
        "messaging_product": "whatsapp",
        "contacts": [
            {
                "input": "923001234567",
                "wa_id": "923001234567"
            }
        ],
        "messages": [
            {"id": "wamid.TEST123"}
        ]
    }

    fake_response.raise_for_status.return_value = None

    with patch(
        "src.whatsapp.client.httpx.post",
        return_value=fake_response
    ) as mock_post, patch(
        "src.whatsapp.client.add_outgoing_message"
    ) as mock_save:

        result = client.send_text_message(
            recipient="923001234567",
            message="Hello from MCP!"
        )

        print("API result:", result)

        # Verify HTTP request
        mock_post.assert_called_once()

        sent_payload = mock_post.call_args.kwargs["json"]

        assert sent_payload["to"] == "923001234567"
        assert sent_payload["text"]["body"] == "Hello from MCP!"

        # Verify outgoing message persistence
        mock_save.assert_called_once_with(
            phone="923001234567",
            wa_message_id="wamid.TEST123",
            content="Hello from MCP!"
        )

        print("SUCCESS: Message request tested!")
        print("SUCCESS: Outgoing message persistence triggered!")


def test_invalid_phone_number():
    client = WhatsAppClient()

    try:
        client.send_text_message(
            recipient="+92 300 1234567",
            message="Hello!"
        )
    except ValueError as error:
        print("Invalid phone correctly rejected:", error)
    else:
        raise AssertionError("Invalid phone was accepted!")


def test_empty_message():
    client = WhatsAppClient()

    try:
        client.send_text_message(
            recipient="923001234567",
            message="   "
        )
    except ValueError as error:
        print("Empty message correctly rejected:", error)
    else:
        raise AssertionError("Empty message was accepted!")


def test_meta_api_error():
    client = WhatsAppClient()

    fake_response = Mock()
    fake_response.status_code = 400
    fake_response.json.return_value = {
        "error": {
            "code": 131031,
            "message": "Business Account locked"
        }
    }

    fake_response.raise_for_status.side_effect = (
        httpx.HTTPStatusError(
            "Bad Request",
            request=Mock(),
            response=fake_response
        )
    )

    with patch(
        "src.whatsapp.client.httpx.post",
        return_value=fake_response
    ):
        try:
            client.send_text_message(
                recipient="923001234567",
                message="Testing error handling"
            )
        except RuntimeError as error:
            print("Meta API error handled:", error)
            assert "131031" in str(error)
        else:
            raise AssertionError("API error was not handled!")


def test_network_error():
    client = WhatsAppClient()

    with patch(
        "src.whatsapp.client.httpx.post",
        side_effect=httpx.ConnectError("Connection failed")
    ):
        try:
            client.send_text_message(
                recipient="923001234567",
                message="Testing network failure"
            )
        except RuntimeError as error:
            print("Network error handled:", error)
            assert "Could not connect" in str(error)
        else:
            raise AssertionError("Network error was not handled!")


if __name__ == "__main__":
    test_successful_message()
    test_invalid_phone_number()
    test_empty_message()
    test_meta_api_error()
    test_network_error()

    print("\nAll WhatsApp client tests passed!")
