
from src.database.connection import get_connection

connection = get_connection()

try:
    cursor = connection.cursor()

    # Inspect the existing schema
    cursor.execute("PRAGMA table_info(messages)")
    columns = {row["name"] for row in cursor.fetchall()}

    has_wa_message_id = "wa_message_id" in columns
    has_status = "status" in columns

    connection.execute("PRAGMA foreign_keys = OFF")
    cursor.execute("BEGIN")

    cursor.execute("""
        CREATE TABLE messages_new (
            message_id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id INTEGER NOT NULL,
            wa_message_id TEXT UNIQUE,
            sender TEXT NOT NULL,
            content TEXT NOT NULL,
            status TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (chat_id) REFERENCES chats(chat_id)
        )
    """)

    # Preserve all existing data, including WhatsApp fields when present
    wa_column = "wa_message_id" if has_wa_message_id else "NULL"
    status_column = "status" if has_status else "NULL"

    cursor.execute(f"""
        INSERT INTO messages_new
            (message_id, chat_id, wa_message_id, sender, content, status, timestamp)
        SELECT
            message_id, chat_id, {wa_column}, sender, content,
            {status_column}, timestamp
        FROM messages
    """)

    cursor.execute("DROP TABLE messages")
    cursor.execute("ALTER TABLE messages_new RENAME TO messages")

    connection.commit()
    print("Messages migration completed successfully!")

except Exception:
    connection.rollback()
    raise

finally:
    connection.execute("PRAGMA foreign_keys = ON")
    connection.close()
