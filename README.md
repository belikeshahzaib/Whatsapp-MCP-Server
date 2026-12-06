# WhatsApp MCP Server

A Python [Model Context Protocol](https://modelcontextprotocol.io) (MCP) server that exposes WhatsApp messaging and local chat management as tools for AI applications such as Claude Desktop. It also includes a webhook receiver for incoming messages and a local simulator of the WhatsApp Cloud API for testing without Meta credentials.

## Features

| Tool | Description |
|------|-------------|
| `ping` | Check server availability |
| `send_message` | Send a text message via the WhatsApp Cloud API |
| `list_chats` | List locally stored chats (paginated) |
| `get_messages` | Get messages belonging to a chat |
| `search_contacts` | Search locally stored contacts |

Supporting components:

- **Webhook server**: receives incoming messages and delivery statuses from Meta (signature-verified), stores them in SQLite, and streams events live over Server-Sent Events.
- **Simulator**: a fake Meta API for offline development and testing.

## Tech Stack

Python · MCP · WhatsApp Cloud API · FastAPI · Uvicorn · SQLite · HTTPX · python-dotenv

## Project Structure

```text
src/
├── mcp_server/
│   └── server.py            # MCP tools
├── webhook/
│   ├── server.py            # FastAPI webhook receiver (/webhook, /events)
│   ├── event_manager.py     # Live event broadcasting (SSE)
│   └── parser.py            # Parses Meta webhook payloads
├── simulator/
│   └── fake_meta_api.py     # Fake Meta API for local testing
├── database/
│   ├── schema.sql
│   ├── connection.py
│   └── repository.py
└── whatsapp/
    ├── __init__.py
    └── client.py            # WhatsApp Cloud API client
tests/
data/
└── whatsapp.db              # created on first init (not committed)
.env.example
requirements.txt
```

## Prerequisites

- Python 3.10 or newer
- Node.js (only needed for the MCP Inspector used by `mcp dev`)
- For real WhatsApp messaging: a [Meta Developer](https://developers.facebook.com/) account with a WhatsApp Business app
- For receiving real messages locally: a tunnel tool such as [ngrok](https://ngrok.com)

You can skip the Meta account entirely and use the [simulator](#local-testing-without-meta-simulator).

## Installation

```bash
git clone https://github.com/belikeshahzaib/Whatsapp-MCP-Server.git
cd Whatsapp-MCP-Server
```

Create and activate a virtual environment.

**Windows (PowerShell)**

```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies and initialize the database:

```bash
pip install -r requirements.txt
python -m src.database.connection
```

## Configuration

Copy the template and fill in your own values:

```bash
# macOS / Linux
cp .env.example .env

# Windows
copy .env.example .env
```

| Variable | Required | Description |
|----------|----------|-------------|
| `WHATSAPP_ACCESS_TOKEN` | Yes | Access token from the Meta dashboard |
| `WHATSAPP_PHONE_NUMBER_ID` | Yes | Phone number ID from **WhatsApp → API Setup** |
| `WHATSAPP_API_VERSION` | Yes | Graph API version, e.g. `v21.0` |
| `WHATSAPP_VERIFY_TOKEN` | Yes (webhook) | A string you choose; Meta sends it back when verifying your webhook |
| `META_APP_SECRET` | Yes (webhook) | App secret from **App settings → Basic**; used to verify request signatures |
| `WHATSAPP_API_BASE_URL` | No | Defaults to `https://graph.facebook.com`. Set to the simulator URL for local testing |
| `SIMULATOR_WEBHOOK_URL` | No | Where the simulator delivers webhooks. Defaults to `http://127.0.0.1:8000/webhook` |

Never commit `.env` or share your tokens.

**Meta account notes**

- Temporary test tokens expire after about 24 hours. Use a System User token for long-term use.
- In test mode, recipient numbers must be added to the allowed list in API Setup.
- Free-form text can only be sent within 24 hours of the recipient's last message; otherwise an approved template is required.

## Running Everything

| Process | Command | Purpose |
|---------|---------|---------|
| MCP server | Started by your MCP client, or `mcp dev src/mcp_server/server.py` | Exposes the tools |
| Webhook server | `uvicorn src.webhook.server:app --port 8000` | Receives incoming messages from Meta |
| Simulator (optional) | `uvicorn src.simulator.fake_meta_api:app --port 9000` | Fake Meta API for offline testing |

Run each in its own terminal, from the project root, with the virtual environment activated. All processes share the same `.env` and the same SQLite database.

### MCP server

Test it with the MCP Inspector:

```bash
mcp dev src/mcp_server/server.py
```

Open the URL printed in the terminal to list and call the tools.

### Use with Claude Desktop

Add this to `claude_desktop_config.json`, using absolute paths and the Python inside your `.venv`:

```json
{
  "mcpServers": {
    "whatsapp": {
      "command": "C:\\path\\to\\Whatsapp-MCP-Server\\.venv\\Scripts\\python.exe",
      "args": ["C:\\path\\to\\Whatsapp-MCP-Server\\src\\mcp_server\\server.py"],
      "cwd": "C:\\path\\to\\Whatsapp-MCP-Server"
    }
  }
}
```

On macOS/Linux use `.venv/bin/python` and forward-slash paths. Restart Claude Desktop afterwards.

## Receiving Messages (Webhook)

Meta can only reach a public HTTPS URL, so for local development expose the webhook with a tunnel:

```bash
uvicorn src.webhook.server:app --port 8000
ngrok http 8000
```

In the Meta dashboard (**WhatsApp → Configuration → Webhook**):

1. Callback URL: `https://<your-ngrok-domain>/webhook`
2. Verify token: the value of `WHATSAPP_VERIFY_TOKEN` in your `.env`
3. Subscribe to the **messages** field

Every incoming request is checked against `META_APP_SECRET`; requests with an invalid signature are rejected.

| Endpoint | Purpose |
|----------|---------|
| `GET /webhook` | Meta's verification handshake |
| `POST /webhook` | Receives messages and status updates |
| `GET /events` | Live stream (Server-Sent Events) of incoming events |

## Local Testing Without Meta (Simulator)

The simulator imitates the WhatsApp Cloud API so you can develop without credentials or a tunnel.

1. Set these in `.env` (use any placeholder values for the token and phone number ID, but keep `META_APP_SECRET` identical for the webhook and simulator):

   ```env
   WHATSAPP_API_BASE_URL=http://127.0.0.1:9000
   SIMULATOR_WEBHOOK_URL=http://127.0.0.1:8000/webhook
   ```

2. Start the webhook server (port 8000) and the simulator (port 9000) in separate terminals.
3. Send a message with the `send_message` tool. The simulator records it instead of contacting Meta.
4. Simulate an incoming message:

   **macOS / Linux**

   ```bash
   curl -X POST http://127.0.0.1:9000/simulate/incoming \
     -H "Content-Type: application/json" \
     -d '{"from": "15551234567", "text": "Hello from the simulator"}'
   ```

   **Windows (PowerShell)**

   ```powershell
   Invoke-RestMethod -Method Post -Uri http://127.0.0.1:9000/simulate/incoming `
     -ContentType "application/json" `
     -Body '{"from": "15551234567", "text": "Hello from the simulator"}'
   ```

   The message is delivered to the webhook, stored in SQLite, and becomes visible through `list_chats` and `get_messages`.

| Endpoint | Purpose |
|----------|---------|
| `POST /{api_version}/{phone_number_id}/messages` | Fake "send message" endpoint |
| `POST /simulate/incoming` | Inject a fake incoming message (`from`, `text`) |
| `POST /simulate/status` | Inject a fake delivery status update |
| `GET /sent-messages` | List messages the simulator has received |
| `GET /health` | Health check |

## Running Tests

```bash
pip install pytest
python -m pytest tests
```

Tests use mocked or local services and do not send real WhatsApp messages.

## Important Notes

- Chats and contacts are stored locally in SQLite (`data/whatsapp.db`).
- Incoming messages and delivery statuses arrive through the webhook server. Conversations from before the webhook was connected are not imported from Meta.
- Real messaging depends on your Meta account setup, permissions, and any business verification requirements.
- Each user must supply their own credentials.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `mcp dev` fails or the Inspector doesn't open | Install Node.js and make sure `npx` is on your PATH |
| `ModuleNotFoundError: src` | Run commands from the project root |
| `401` / `OAuthException` from WhatsApp | Access token expired or invalid; generate a new one |
| Message not delivered in test mode | Add the recipient to the allowed list in Meta API Setup |
| Webhook request rejected | `META_APP_SECRET` or `WHATSAPP_VERIFY_TOKEN` doesn't match the value in Meta (or the one used by the simulator) |
| Messages still go to Meta while testing | `WHATSAPP_API_BASE_URL` isn't set in `.env`; restart the MCP server after changing it |

## License

MIT. Add a `LICENSE` file to the repository (or replace this with your chosen license).
