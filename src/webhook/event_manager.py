import asyncio

clients = set()


async def broadcast_event(event: dict):
    disconnected = set()

    for queue in clients:
        try:
            queue.put_nowait(event)
        except Exception:
            disconnected.add(queue)

    clients.difference_update(disconnected)


async def subscribe():
    queue = asyncio.Queue()
    clients.add(queue)
    return queue


def unsubscribe(queue):
    clients.discard(queue)