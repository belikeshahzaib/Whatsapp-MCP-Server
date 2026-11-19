
import asyncio
import json
import hmac
import hashlib
import socket

import httpx
import uvicorn

from src.webhook.server import app, APP_SECRET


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

    # Find an available local port.
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("127.0.0.1", 0))
    sock.listen()
    sock.setblocking(False)

    port = sock.getsockname()[1]

    # Start Uvicorn in the background.
    config = uvicorn.Config(
        app,
        log_level="error"
    )

    server = uvicorn.Server(config)

    server_task = asyncio.create_task(
        server.serve(sockets=[sock])
    )

    try:
        # Wait until the server is ready.
        for _ in range(100):
            if server.started:
                break
            await asyncio.sleep(0.05)
        else:
            raise RuntimeError("Uvicorn server failed to start")

        async with httpx.AsyncClient(
            base_url=f"http://127.0.0.1:{port}",
            timeout=10
        ) as client:

            async with client.stream("GET", "/events") as stream:

                assert stream.status_code == 200
                print("SSE HTTP connection established!")

                # Allow the SSE subscriber to register.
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
                else:
                    raise AssertionError("No SSE event received")

    finally:
        # Always stop the temporary server.
        server.should_exit = True
        await server_task


if __name__ == "__main__":
    asyncio.run(test_sse_endpoint())
