
import uuid

from src.database.repository import (
    get_or_create_chat,
    add_outgoing_message,
    get_messages
)


def test_outgoing_message_persistence():
    phone = "923009999999"

    # Generate a unique WhatsApp ID for every test run.
    wa_message_id = f"wamid.OUTGOING_TEST_{uuid.uuid4().hex}"

    content = "Testing outgoing message persistence"

    chat_id = get_or_create_chat(phone)

    message_id = add_outgoing_message(
        phone=phone,
        wa_message_id=wa_message_id,
        content=content
    )

    result = get_messages(chat_id)

    saved_message = next(
        (
            message for message in result["messages"]
            if message["wa_message_id"] == wa_message_id
        ),
        None
    )

    assert saved_message is not None
    assert saved_message["sender"] == "me"
    assert saved_message["content"] == content
    assert saved_message["status"] == "sent"

    print("Outgoing message saved successfully!")
    print("Message ID:", message_id)
    print("WhatsApp ID:", wa_message_id)
    print("Chat ID:", chat_id)


if __name__ == "__main__":
    test_outgoing_message_persistence()
    print("\nOutgoing message persistence test passed!")
    