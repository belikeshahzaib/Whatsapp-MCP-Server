
import os
import re

import httpx
from dotenv import load_dotenv
from src.database.repository import add_outgoing_message


class WhatsAppClient:

    def __init__(self):
        load_dotenv()

        self.access_token = os.getenv("WHATSAPP_ACCESS_TOKEN")
        self.phone_number_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
        self.api_version = os.getenv("WHATSAPP_API_VERSION")

        # Defaults to the real Meta Graph API.
        self.api_base_url = os.getenv(
            "WHATSAPP_API_BASE_URL",
            "https://graph.facebook.com"
        ).rstrip("/")

        if not self.access_token:
            raise ValueError("WHATSAPP_ACCESS_TOKEN is missing.")

        if not self.phone_number_id:
            raise ValueError("WHATSAPP_PHONE_NUMBER_ID is missing.")

        if not self.api_version:
            raise ValueError("WHATSAPP_API_VERSION is missing.")

        self.url = (
            f"{self.api_base_url}/"
            f"{self.api_version}/{self.phone_number_id}/messages"
        )

    def send_text_message(
        self,
        recipient: str,
        message: str,
        preview_url: bool = False
    ) -> dict:

        if not re.fullmatch(r"[1-9][0-9]{7,14}", recipient):
            raise ValueError("Invalid international phone number.")

        if not isinstance(message, str) or not message.strip():
            raise ValueError("Message cannot be empty.")

        if len(message) > 4096:
            raise ValueError("Message cannot exceed 4096 characters.")

        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
        }

        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": recipient,
            "type": "text",
            "text": {
                "preview_url": preview_url,
                "body": message,
            },
        }

        try:
            response = httpx.post(
                self.url,
                headers=headers,
                json=payload,
                timeout=20.0,
            )
            response.raise_for_status()

            result = response.json()

            # Save the outgoing message after API acceptance.
            messages = result.get("messages", [])

            if messages and messages[0].get("id"):
                add_outgoing_message(
                    phone=recipient,
                    wa_message_id=messages[0]["id"],
                    content=message
                )

            return result

        except httpx.HTTPStatusError as error:
            try:
                error_data = error.response.json()
                api_error = error_data.get("error", {})

                raise RuntimeError(
                    f"WhatsApp API error "
                    f"{api_error.get('code', 'unknown')}: "
                    f"{api_error.get('message', 'Request failed')}"
                ) from None

            except ValueError:
                raise RuntimeError(
                    f"WhatsApp API returned HTTP "
                    f"{error.response.status_code}."
                ) from None

        except httpx.RequestError as error:
            raise RuntimeError(
                f"Could not connect to WhatsApp API: "
                f"{type(error).__name__}"
            ) from None
