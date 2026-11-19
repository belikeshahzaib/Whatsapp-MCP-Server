
from src.database.connection import get_connection
from src.database.repository import get_or_create_chat

# Get a valid chat ID (creates the contact and chat if needed)
chat_id = get_or_create_chat("923001112233")

connection = get_connection()

try:
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO messages (chat_id, sender, content)
        VALUES (?, ?, ?)
        """,
        (chat_id, "Ahmad", "Hello Ali!")
    )

    connection.commit()

    message_id = cursor.lastrowid

    cursor.execute(
        "SELECT * FROM messages WHERE message_id = ?",
        (message_id,)
    )

    message = cursor.fetchone()

    print(dict(message))
    print("Message inserted successfully!")

finally:
    connection.close()
