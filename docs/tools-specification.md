# WhatsApp MCP Server — Tool Specifications

## 1. send_message

**Description:** Sends a text message to a specified WhatsApp recipient through the WhatsApp Cloud API.

**Data source:** WhatsApp Cloud API.

### Proposed Input Schema

```json
{
  "type": "object",
  "properties": {
    "to": {
      "type": "string",
      "description": "Recipient phone number in international format, digits only, including country code.",
      "pattern": "^[1-9][0-9]{7,14}$"
    },
    "message": {
      "type": "string",
      "description": "Text message to send.",
      "minLength": 1,
      "maxLength": 4096
    },
    "preview_url": {
      "type": "boolean",
      "description": "Whether URLs in the message should generate link previews."
    }
  },
  "required": ["to", "message"],
  "additionalProperties": false
}
```

### Example Invocation

```json
{
  "to": "923001234567",
  "message": "I'll be 10 minutes late.",
  "preview_url": false
}
```

### Example Output

```json
{
  "success": true,
  "message_id": "wamid.example123",
  "status": "accepted",
  "recipient": "923001234567"
}
```

**Important:** `accepted` means WhatsApp accepted the outgoing message request. It does not guarantee delivery or that the recipient has read the message.

---

## 2. list_chats

**Description:** Retrieves a paginated list of conversations stored in the local SQLite database, ordered by most recent activity.

**Data source:** Local SQLite database, populated through incoming webhook events and outgoing messages.

### Proposed Input Schema

```json
{
  "type": "object",
  "properties": {
    "limit": {
      "type": "integer",
      "description": "Maximum number of conversations to return. Defaults to 20.",
      "minimum": 1,
      "maximum": 100
    },
    "cursor": {
      "type": "string",
      "description": "Opaque pagination cursor returned by a previous request."
    }
  },
  "additionalProperties": false
}
```

### Example Invocation

```json
{
  "limit": 20
}
```

### Example Output

```json
{
  "chats": [
    {
      "chat_id": "923001234567",
      "contact_name": "Ali",
      "last_message": "See you tomorrow!",
      "last_message_at": "2026-11-15T18:30:00Z"
    }
  ],
  "next_cursor": "opaque_cursor_value"
}
```

---

## 3. get_messages

**Description:** Retrieves paginated messages belonging to a specific WhatsApp conversation from the local SQLite database.

**Data source:** Local SQLite database, containing messages received through webhooks and messages sent through the server.

### Proposed Input Schema

```json
{
  "type": "object",
  "properties": {
    "chat_id": {
      "type": "string",
      "description": "WhatsApp ID of the conversation."
    },
    "limit": {
      "type": "integer",
      "description": "Maximum number of messages to return. Defaults to 20.",
      "minimum": 1,
      "maximum": 100
    },
    "cursor": {
      "type": "string",
      "description": "Opaque pagination cursor returned by a previous request."
    }
  },
  "required": ["chat_id"],
  "additionalProperties": false
}
```

### Example Invocation

```json
{
  "chat_id": "923001234567",
  "limit": 20
}
```

### Example Output

```json
{
  "chat_id": "923001234567",
  "messages": [
    {
      "message_id": "wamid.example123",
      "direction": "incoming",
      "text": "Are you coming today?",
      "timestamp": "2026-11-15T18:00:00Z"
    },
    {
      "message_id": "wamid.example456",
      "direction": "outgoing",
      "text": "Yes, I'll be there.",
      "timestamp": "2026-11-15T18:05:00Z"
    }
  ],
  "next_cursor": "opaque_cursor_value"
}
```

---

## 4. search_contacts

**Description:** Searches the locally maintained contact index using a contact's name or phone number and returns matching contacts.

**Data source:** Local SQLite contact index, maintained using available contact information and incoming webhook events.

### Proposed Input Schema

```json
{
  "type": "object",
  "properties": {
    "query": {
      "type": "string",
      "description": "Contact name or phone number to search for.",
      "minLength": 1,
      "maxLength": 100
    },
    "limit": {
      "type": "integer",
      "description": "Maximum number of matching contacts. Defaults to 20.",
      "minimum": 1,
      "maximum": 100
    },
    "cursor": {
      "type": "string",
      "description": "Opaque pagination cursor returned by a previous request."
    }
  },
  "required": ["query"],
  "additionalProperties": false
}
```

### Example Invocation

```json
{
  "query": "Ali",
  "limit": 10
}
```

### Example Output

```json
{
  "contacts": [
    {
      "contact_id": "923001234567",
      "name": "Ali",
      "phone": "923001234567"
    },
    {
      "contact_id": "923009876543",
      "name": "Ali Ahmed",
      "phone": "923009876543"
    }
  ],
  "next_cursor": null
}
```

---

## General Design Notes

1. **Pagination:** Read/search tools support pagination using `limit` and `cursor`.
2. **Default limit:** If the client does not provide a limit, the server applies a default of 20.
3. **Maximum limit:** No request can retrieve more than 100 records at once.
4. **Database:** Chat and contact information is stored locally in SQLite.
5. **Message status:** Outgoing message acceptance, delivery, and read status are distinct states. Delivery/read updates can be received through WhatsApp webhooks.
6. **Validation:** The MCP server validates incoming arguments against the defined schemas and performs any additional application-level validation required.