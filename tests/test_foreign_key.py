import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.database.connection import get_connection

connection = get_connection()

try:
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO messages (chat_id, sender, content)
        VALUES (?, ?, ?)
        """,
        (999, "Ahmad", "Testing invalid chat")
    )

    connection.commit()
    print("Unexpected: invalid message was accepted!")

except Exception as error:
    connection.rollback()
    print("Foreign key protection working!")
    print(error)

finally:
    connection.close()