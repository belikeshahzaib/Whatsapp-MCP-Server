# WhatsApp MCP Server — Network Analysis



## 1. Introduction



This document explains the network architecture, communication protocols, data flow, and security mechanisms used in the WhatsApp MCP Server project.



The system connects the WhatsApp Cloud API to a Python backend through webhooks. It receives incoming messages and delivery-status updates, stores relevant information in SQLite, and broadcasts events to connected clients using Server-Sent Events (SSE).



## 2. System Architecture



The system consists of the following components:



1\. \*\*WhatsApp Cloud API (Meta):\*\* Sends webhook notifications and handles outgoing messages.

2\. \*\*FastAPI Webhook Server:\*\* Receives and processes incoming HTTP requests.

3\. \*\*Webhook Signature Validator:\*\* Verifies requests using HMAC-SHA256.

4\. \*\*Webhook Parser:\*\* Extracts incoming messages and message-status events from JSON payloads.

5\. \*\*SQLite Database:\*\* Stores contacts, chats, and messages, including WhatsApp message IDs and delivery statuses.

6\. \*\*Event Manager:\*\* Distributes received webhook events to connected clients.

7\. \*\*SSE Endpoint:\*\* Streams real-time events over HTTP.

8\. \*\*MCP Server:\*\* Exposes messaging and chat-management functionality to AI applications through the Model Context Protocol using STDIO transport.



## 3. Network Communication Flow



### 3.1 Incoming Messages



The incoming-message workflow is:



1\. A user sends a message through WhatsApp.

2\. Meta sends an HTTPS POST request to the configured webhook URL.

3\. FastAPI receives the request body and signature.

4\. The server validates the `X-Hub-Signature-256` header using HMAC-SHA256 and the Meta App Secret.

5\. The webhook parser extracts message information.

6\. The repository identifies or creates the corresponding contact and chat.

7\. The message is inserted into SQLite using its WhatsApp message ID to prevent duplicates.

8\. The event manager broadcasts the event to connected SSE clients.



### 3.2 Webhook Verification



Meta verifies the webhook endpoint through an HTTP GET request.



The server checks:

\- `hub.mode`

\- `hub.verify\_token`

\- `hub.challenge`



If the verification token is valid and the mode is `subscribe`, the server returns the challenge as plain text. Otherwise, it responds with HTTP 403.



### 3.3 Message Status Updates



Meta sends webhook notifications when an outgoing message changes status.



The supported statuses are:

\- Sent

\- Delivered

\- Read

\- Failed



The server extracts the WhatsApp message ID and status, then updates the corresponding database record.



### 3.4 Real-Time Event Streaming



The `/events` endpoint uses Server-Sent Events (SSE).



Connected clients receive events through an HTTP streaming connection using the `text/event-stream` media type.



The server also sends periodic keep-alive comments to help maintain idle connections.



## 4. Communication Protocols



| Protocol / Technology | Purpose |

|---|---|

| TCP | Reliable transport for network communication |

| IP | Addressing and routing packets |

| DNS | Resolves hostnames into IP addresses |

| HTTPS | Secure communication with Meta's API and webhook endpoint |

| HTTP GET | Meta webhook verification |

| HTTP POST | Webhook event delivery |

| TLS | Encrypts HTTP communication |

| HMAC-SHA256 | Verifies webhook request authenticity and integrity |

| SSE | Streams real-time webhook events to connected clients |

| STDIO | Communication transport used by the MCP server |



## 5. Security Mechanisms



### 5.1 HTTPS and TLS



HTTPS protects communication between the webhook server and external services by encrypting network traffic using TLS.



### 5.2 Webhook Signature Verification



The server validates incoming webhook requests using the Meta App Secret.



It calculates an HMAC-SHA256 digest from the raw request body and compares the expected signature with the received `X-Hub-Signature-256` header using a constant-time comparison.



Requests with missing or invalid signatures are rejected with HTTP 401.



### 5.3 Idempotency



WhatsApp message IDs are stored in a unique database column.



If Meta sends the same webhook event more than once, duplicate message insertion is prevented.



This helps protect the database against duplicate deliveries.



### 5.4 Environment Variables



Sensitive configuration values, including API tokens, the webhook verification token, and the Meta App Secret, are stored in environment variables rather than hardcoded into source code.



The `.env` file is excluded from Git tracking.



## 6. Network Analysis Using Wireshark



Wireshark can be used to observe the network communication involved in the project.



The following activities can be examined:



1\. DNS queries generated when resolving external service hostnames.

2\. TCP three-way handshakes used to establish connections.

3\. TLS handshakes used to establish encrypted HTTPS sessions.

4\. HTTPS connections between the backend and external services.

5\. HTTP streaming connections used by the SSE endpoint.



\*\*Important:\*\* HTTPS traffic is encrypted. Without appropriate TLS decryption, Wireshark cannot reveal the actual webhook JSON payload or application data. Network analysis should therefore focus on observable connection metadata, packet exchanges, and protocol behavior.



## 7. Testing and Validation



The following components have been tested locally:



| Test | Result |

|---|---|

| Webhook verification | Passed |

| Valid HMAC signature | Passed |

| Invalid signature rejection | Passed |

| Invalid JSON rejection | Passed |

| Incoming message parsing | Passed |

| Message idempotency | Passed |

| Delivery-status parsing | Passed |

| Database status updates | Passed |

| Webhook status integration | Passed |

| SSE event broadcasting | Passed |

| SSE HTTP streaming endpoint | Passed |



These tests validate the local implementation using test payloads. They do not, by themselves, establish successful end-to-end delivery from Meta's production WhatsApp Cloud API.



## 8. Limitations



\- A publicly accessible HTTPS webhook URL is required for actual Meta webhook delivery.

\- Real Meta integration depends on successful application configuration and access to the WhatsApp Cloud API.

\- HTTPS encryption limits visibility into application payloads during ordinary packet capture.

\- SSE provides server-to-client event streaming and does not provide a bidirectional communication channel.

\- Local simulated tests cannot replace testing with actual Meta webhook events.



## 9. Conclusion



The WhatsApp MCP Server combines HTTP-based webhook communication, secure request validation, database persistence, and SSE event streaming.



These mechanisms allow the backend to receive WhatsApp events, prevent duplicate message storage, update delivery statuses, and distribute real-time notifications while maintaining a separation between the webhook service and the MCP server.



