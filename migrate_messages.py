
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from database.connection import get_connection

connection = get_connection()

try:
    # Temporarily disable foreign-key enforcement
    connection.execute("PRAGMA foreign_keys = OFF")

    cursor = connection.cursor()
    cursor.execute("BEGIN")

    # Create the replacement table with the foreign key
    cursor.execute("""
        CREATE TABLE messages_new (
            message_id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id INTEGER NOT NULL,
            sender TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (chat_id)
                REFERENCES chats(chat_id)
        )
    """)

    # Copy existing messages
    cursor.execute("""
        INSERT INTO messages_new
            (message_id, chat_id, sender, content, timestamp)
        SELECT
            message_id, chat_id, sender, content, timestamp
        FROM messages
    """)

    # Replace the old table
    cursor.execute("DROP TABLE messages")
    cursor.execute("ALTER TABLE messages_new RENAME TO messages")

    connection.commit()

    print("Migration completed successfully!")

except Exception:
    connection.rollback()
    raise

finally:
    # Restore foreign-key enforcement
    connection.execute("PRAGMA foreign_keys = ON")
    connection.close()
