import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from database.connection import get_connection, DB_PATH

print("Database:", DB_PATH)

connection = get_connection()

try:
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM messages")

    for row in cursor.fetchall():
        print(dict(row))

finally:
    connection.close()