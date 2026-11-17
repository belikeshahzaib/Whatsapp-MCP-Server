import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from database.connection import get_connection

connection = get_connection()

try:
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO messages (chat_id, sender, content)
        VALUES (?, ?, ?)
        """,
        (101, "Ahmad", "Hello Ali!")
    )

    connection.commit()
    cursor.execute("SELECT * FROM messages")

    messages = cursor.fetchall()
    
    for message in messages:
        print(dict(message))

    print("Message inserted successfully!")

finally:
    connection.close()