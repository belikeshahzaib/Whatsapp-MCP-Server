
from src.database.connection import get_connection

connection = get_connection()

try:
    cursor = connection.cursor()

    cursor.execute("PRAGMA table_info(messages)")
    columns = [row["name"] for row in cursor.fetchall()]

    if "status" not in columns:
        cursor.execute(
            "ALTER TABLE messages ADD COLUMN status TEXT"
        )

    connection.commit()
    print("Message status migration successful!")

finally:
    connection.close()
