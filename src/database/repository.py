from .connection import get_connection

def add_contact(name: str, phone: str):
    """Insert a new contact into the database"""

    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            """
            INSERT INTO contacts (name, phone)
            VALUES(?, ?)

            """,
            (name, phone)
        )

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


def search_contacts(
    query: str,
    limit: int = 20,
    cursor: int | None = None
):
    """Search contacts using cursor pagination."""

    conn = get_connection()

    try:
        db = conn.cursor()
        pattern = f"%{query}%"

        if cursor is None:
            db.execute(
                """
                SELECT contact_id, name, phone
                FROM contacts
                WHERE name LIKE ? OR phone LIKE ?
                ORDER BY contact_id ASC
                LIMIT ?
                """,
                (pattern, pattern, limit + 1)
            )
        else:
            db.execute(
                """
                SELECT contact_id, name, phone
                FROM contacts
                WHERE (name LIKE ? OR phone LIKE ?)
                  AND contact_id > ?
                ORDER BY contact_id ASC
                LIMIT ?
                """,
                (pattern, pattern, cursor, limit + 1)
            )

        columns = [col[0] for col in db.description]
        contacts = [
            dict(zip(columns, row))
            for row in db.fetchall()
        ]

        has_more = len(contacts) > limit
        contacts = contacts[:limit]

        next_cursor = (
            contacts[-1]["contact_id"]
            if has_more else None
        )

        return {
            "contacts": contacts,
            "next_cursor": next_cursor
        }

    finally:
        conn.close()



def get_messages(
    chat_id: int,
    limit: int = 20,
    cursor: int | None = None
):
    """Retrieve messages from a chat using cursor pagination."""

    connection = get_connection()

    try:
        db = connection.cursor()

        # Fetch one extra record to determine whether another page exists.
        if cursor is None:
            db.execute(
                """
                SELECT *
                FROM messages
                WHERE chat_id = ?
                ORDER BY message_id DESC
                LIMIT ?
                """,
                (chat_id, limit + 1)
            )
        else:
            db.execute(
                """
                SELECT *
                FROM messages
                WHERE chat_id = ? AND message_id < ?
                ORDER BY message_id DESC
                LIMIT ?
                """,
                (chat_id, cursor, limit + 1)
            )

        columns = [col[0] for col in db.description]
        messages = [
            dict(zip(columns, row))
            for row in db.fetchall()
        ]

        # Check whether another page exists.
        has_more = len(messages) > limit

        # Return only the requested number of messages.
        messages = messages[:limit]

        # Cursor points to the last returned message.
        next_cursor = (
            messages[-1]["message_id"]
            if has_more else None
        )

        return {
            "messages": messages,
            "next_cursor": next_cursor
        }

    finally:
        connection.close()



def add_chat(contact_id: int):
    """Create a new chat for an existing contact."""
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO chats (contact_id)
            VALUES (?)
            """,
            (contact_id,)
        )

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()       



def list_chats(
    limit: int = 20,
    cursor: int | None = None
):
    """Retrieve chats using cursor pagination."""

    connection = get_connection()

    try:
        db_cursor = connection.cursor()

        db_cursor.execute(
            """
            SELECT
                chats.chat_id,
                contacts.name,
                contacts.phone,
                chats.last_message_at
            FROM chats
            JOIN contacts
                ON chats.contact_id = contacts.contact_id
            WHERE (? IS NULL OR chats.chat_id < ?)
            ORDER BY chats.chat_id DESC
            LIMIT ?
            """,
            (cursor, cursor, limit + 1)
        )

        rows = db_cursor.fetchall()
        chats = [dict(row) for row in rows]

        has_more = len(chats) > limit
        chats = chats[:limit]

        next_cursor = (
            chats[-1]["chat_id"]
            if has_more else None
        )

        return {
            "chats": chats,
            "next_cursor": next_cursor
        }

    finally:
        connection.close()



def add_message(chat_id: int, sender: str, content: str):
    """Insert a message and update the chat's latest message timestamp."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO messages (chat_id, sender, content)
            VALUES (?, ?, ?)
            """,
            (chat_id, sender, content)
        )

        message_id = cursor.lastrowid

        cursor.execute(
            """
            UPDATE chats
            SET last_message_at = CURRENT_TIMESTAMP
            WHERE chat_id = ?
            """,
            (chat_id,)
        )

        connection.commit()

        return message_id

    finally:
        connection.close()
def add_incoming_message(
    chat_id: int,
    wa_message_id: str,
    sender: str,
    content: str
):
    """Store an incoming WhatsApp message only once."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT OR IGNORE INTO messages
            (chat_id, sender, content, wa_message_id)
            VALUES (?, ?, ?, ?)
            """,
            (chat_id, sender, content, wa_message_id)
        )

        inserted = cursor.rowcount == 1

        if inserted:
            cursor.execute(
                """
                UPDATE chats
                SET last_message_at = CURRENT_TIMESTAMP
                WHERE chat_id = ?
                """,
                (chat_id,)
            )

        connection.commit()

        return inserted

    finally:
        connection.close()


def update_message_status(wa_message_id: str, status: str):
    """Update delivery status using WhatsApp's message ID."""

    allowed_statuses = {"sent", "delivered", "read", "failed"}

    if status not in allowed_statuses:
        raise ValueError("Invalid WhatsApp message status")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE messages
            SET status = ?
            WHERE wa_message_id = ?
            """,
            (status, wa_message_id)
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()

def get_or_create_chat(phone: str):
    """Find an existing chat by phone number or create one."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Find existing contact
        cursor.execute(
            "SELECT contact_id FROM contacts WHERE phone = ?",
            (phone,)
        )
        contact = cursor.fetchone()

        if contact:
            contact_id = contact["contact_id"]
        else:
            cursor.execute(
                """
                INSERT INTO contacts (name, phone)
                VALUES (?, ?)
                """,
                (phone, phone)
            )
            contact_id = cursor.lastrowid

        # Find existing chat
        cursor.execute(
            "SELECT chat_id FROM chats WHERE contact_id = ?",
            (contact_id,)
        )
        chat = cursor.fetchone()

        if chat:
            chat_id = chat["chat_id"]
        else:
            cursor.execute(
                "INSERT INTO chats (contact_id) VALUES (?)",
                (contact_id,)
            )
            chat_id = cursor.lastrowid

        connection.commit()
        return chat_id

    finally:
        connection.close()


def add_outgoing_message(
    phone: str,
    wa_message_id: str,
    content: str
):
    """Store an outgoing WhatsApp message."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Find or create the recipient's chat.
        cursor.execute(
            "SELECT contact_id FROM contacts WHERE phone = ?",
            (phone,)
        )
        contact = cursor.fetchone()

        if contact:
            contact_id = contact["contact_id"]
        else:
            cursor.execute(
                """
                INSERT INTO contacts (name, phone)
                VALUES (?, ?)
                """,
                (phone, phone)
            )
            contact_id = cursor.lastrowid

        cursor.execute(
            "SELECT chat_id FROM chats WHERE contact_id = ?",
            (contact_id,)
        )
        chat = cursor.fetchone()

        if chat:
            chat_id = chat["chat_id"]
        else:
            cursor.execute(
                "INSERT INTO chats (contact_id) VALUES (?)",
                (contact_id,)
            )
            chat_id = cursor.lastrowid

        cursor.execute(
            """
            INSERT INTO messages
                (chat_id, wa_message_id, sender, content, status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (chat_id, wa_message_id, "me", content, "sent")
        )

        cursor.execute(
            """
            UPDATE chats
            SET last_message_at = CURRENT_TIMESTAMP
            WHERE chat_id = ?
            """,
            (chat_id,)
        )

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()
