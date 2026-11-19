
import asyncio
import json
import hmac
import hashlib
import httpx

from src.webhook.server import APP_SECRET


async def test_sse_endpoint():

    body = b'''{
        "object": "whatsapp_business_account",
        "entry": [{
            "changes": [{
                "value": {
                    "messages": [{
                        "id": "wamid.SSE123",
                        "from": "923001234567",
                        "timestamp": "1795000000",
                        "type": "text",
                        "text": {"body": "Hello from SSE!"}
                    }]
                }
            }]
        }]
    }'''

    signature = "sha256=" + hmac.new(
        APP_SECRET.encode(),
        body,
        hashlib.sha256
    ).hexdigest()

    async with httpx.AsyncClient(
        base_url="http://127.0.0.1:8000",
        timeout=10
    ) as client:

        async with client.stream("GET", "/events") as stream:

            assert stream.status_code == 200
            print("SSE HTTP connection established!")

            # Give the server time to register this subscriber.
            await asyncio.sleep(0.3)

            response = await client.post(
                "/webhook",
                content=body,
                headers={
                    "Content-Type": "application/json",
                    "X-Hub-Signature-256": signature
                }
            )

            assert response.status_code == 200

            async for line in stream.aiter_lines():
                if line.startswith("data: "):
                    event = json.loads(line[6:])

                    assert event["text"] == "Hello from SSE!"
                    assert event["from"] == "923001234567"

                    print("Real-time SSE event received!")
                    break


if __name__ == "__main__":
    asyncio.run(test_sse_endpoint())
