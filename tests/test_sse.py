
import asyncio
from src.webhook.event_manager import subscribe, unsubscribe, broadcast_event


async def test_sse_broadcast():

    queue = await subscribe()

    test_event = {
        "event_type": "incoming_message",
        "from": "923001234567",
        "text": "Hello Ali!"
    }

    await broadcast_event(test_event)

    received = await asyncio.wait_for(queue.get(), timeout=2)

    assert received == test_event

    unsubscribe(queue)

    print("SSE event broadcast test passed!")


if __name__ == "__main__":
    asyncio.run(test_sse_broadcast())
