
# WhatsApp MCP Server

A Python-based Model Context Protocol (MCP) server that exposes WhatsApp messaging and local chat-management capabilities as tools for AI applications.

## Features

- **ping** — Check server availability.
- **send_message** — Send text messages using the WhatsApp Cloud API.
- **list_chats** — Retrieve locally stored chats with pagination.
- **get_messages** — Retrieve messages belonging to a chat.
- **search_contacts** — Search locally stored contacts.

## Tech Stack

- Python
- Model Context Protocol (MCP)
- WhatsApp Cloud API
- SQLite
- HTTPX
- python-dotenv

## Project Structure

```text
src/
├── mcp_server/
│   └── server.py
├── database/
│   ├── schema.sql
│   ├── connection.py
│   └── repository.py
└── whatsapp/
    ├── __init__.py
    └── client.py

data/
    └── whatsapp.db
```

## Requirements

- Python 3.11 or newer
- A Meta Developer account
- WhatsApp Cloud API credentials

## Installation

Clone the repository:

```bash
git clone https://github.com/belikeshahzaib/Whatsapp-MCP-Server.git
cd Whatsapp-MCP-Server
```

Create and activate a virtual environment:

**Windows PowerShell**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Initialize the database:

```bash
python -m src.database.connection
```

## Environment Configuration

Create a `.env` file in the project root using `.env.example` as a template.

Configure these variables:

```env
WHATSAPP_ACCESS_TOKEN=your_access_token
WHATSAPP_PHONE_NUMBER_ID=your_phone_number_id
WHATSAPP_BUSINESS_ACCOUNT_ID=your_waba_id
WHATSAPP_API_VERSION=your_graph_api_version
GROQ_API_KEY=your_groq_api_key
```

Use your own Meta Developer credentials. Never commit your `.env` file or share access tokens publicly.

## Running the MCP Server

Launch the server with MCP Inspector:

```bash
mcp dev src/mcp_server/server.py
```

The Inspector allows you to discover and test the available MCP tools.

## Running Tests

```bash
python test_whatsapp_client.py
python test_send_message_tool.py
```

These tests use mocked API responses and do not require a real WhatsApp message to be sent.

## Important Notes

- Chat and contact information is stored locally in SQLite.
- The server does not automatically retrieve historical WhatsApp conversations from Meta.
- Actual WhatsApp messaging depends on Meta account configuration, permissions, and applicable business verification requirements.
- Each developer must configure their own credentials.

## License

To be determined.
