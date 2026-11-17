import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from database.connection import get_connection

connection = get_connection()

try:
    cursor = connection.cursor()

    cursor.execute(
        "UPDATE messages SET chat_id = 1 WHERE chat_id = 101"
    )

    connection.commit()

    print(f"Updated {cursor.rowcount} messages.")

finally:
    connection.close()