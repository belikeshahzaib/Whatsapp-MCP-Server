
const chatList = document.getElementById("chatList");
const searchInput = document.getElementById("searchInput");

const welcomeScreen = document.getElementById("welcomeScreen");
const conversation = document.getElementById("conversation");

const contactName = document.getElementById("contactName");
const contactPhone = document.getElementById("contactPhone");

const messagesContainer = document.getElementById("messages");

let chats = [];
let selectedChatId = null;


// Load conversations
async function loadChats() {
    try {
        const response = await fetch("/api/chats");

        if (!response.ok) {
            throw new Error("Could not load conversations");
        }

        const data = await response.json();

        chats = data.chats || [];

        renderChats(chats);

    } catch (error) {
        console.error(error);
        chatList.textContent = "Failed to load conversations.";
    }
}


// Send outgoing messages
const messageForm = document.getElementById("messageForm");
const messageInput = document.getElementById("messageInput");
const sendButton = document.getElementById("sendButton");

messageForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    if (selectedChatId === null) return;

    const chat = chats.find(
        item => item.chat_id === selectedChatId
    );

    if (!chat) return;

    const message = messageInput.value.trim();

    if (!message) return;

    sendButton.disabled = true;

    try {
        const response = await fetch("/api/messages", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                recipient: chat.phone,
                message: message
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Message sending failed");
        }

        messageInput.value = "";

        await loadMessages(selectedChatId);
        await loadChats();

        console.log("Message sent successfully:", result);

    } catch (error) {
        alert(error.message);
        console.error(error);

    } finally {
        sendButton.disabled = false;
        messageInput.focus();
    }
});



// Render sidebar
function renderChats(chatData) {
    chatList.innerHTML = "";

    if (chatData.length === 0) {
        chatList.textContent = "No conversations found.";
        return;
    }

    chatData.forEach(chat => {
        const item = document.createElement("div");

        item.className = "chat-item";

        if (chat.chat_id === selectedChatId) {
            item.classList.add("active");
        }

        const avatar = document.createElement("div");
        avatar.className = "chat-avatar";
        avatar.textContent = (
            chat.name || chat.phone || "?"
        ).charAt(0).toUpperCase();

        const details = document.createElement("div");
        details.className = "chat-details";

        const name = document.createElement("h3");
        name.textContent = chat.name || chat.phone;

        const phone = document.createElement("p");
        phone.textContent = chat.phone;

        details.append(name, phone);
        item.append(avatar, details);

        item.addEventListener("click", () => selectChat(chat));

        chatList.appendChild(item);
    });
}


// Search conversations
searchInput.addEventListener("input", () => {
    const query = searchInput.value.toLowerCase();

    const filtered = chats.filter(chat =>
        (chat.name || "").toLowerCase().includes(query) ||
        (chat.phone || "").toLowerCase().includes(query)
    );

    renderChats(filtered);
});


// Select conversation
async function selectChat(chat) {
    selectedChatId = chat.chat_id;

    renderChats(
        chats.filter(item => {
            const query = searchInput.value.toLowerCase();

            return (
                (item.name || "").toLowerCase().includes(query) ||
                (item.phone || "").toLowerCase().includes(query)
            );
        })
    );

    welcomeScreen.style.display = "none";
    conversation.style.display = "flex";

    contactName.textContent = chat.name || chat.phone;
    contactPhone.textContent = chat.phone;

    await loadMessages(chat.chat_id);
}


// Load messages
async function loadMessages(chatId) {
    messagesContainer.innerHTML = `
        <p class="empty-state">Loading messages...</p>
    `;

    try {
        const response = await fetch(
            `/api/chats/${chatId}/messages`
        );

        if (!response.ok) {
            throw new Error("Could not load messages");
        }

        const data = await response.json();

        // Ignore a response if the user switched conversations.
        if (chatId !== selectedChatId) return;

        const messages = data.messages || [];

        renderMessages(messages);

    } catch (error) {
        console.error(error);
        messagesContainer.textContent = "Failed to load messages.";
    }
}


// Format message time
function formatTime(timestamp) {
    if (!timestamp) return "";

    const date = new Date(timestamp.replace(" ", "T"));

    if (Number.isNaN(date.getTime())) return "";

    return date.toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit"
    });
}


// Delivery status
function getStatus(status) {
    const icons = {
        sent: "✓",
        delivered: "✓✓",
        read: "✓✓",
        failed: "!"
    };

    if (!status || !icons[status]) return "";

    const className = status === "read" ? "read" : "";

    return `
        <span class="message-status ${className}"
              title="${status}">
            ${icons[status]}
        </span>
    `;
}


// Render messages
function renderMessages(messages) {
    messagesContainer.innerHTML = "";

    if (messages.length === 0) {
        messagesContainer.innerHTML = `
            <p class="empty-state">No messages yet.</p>
        `;
        return;
    }

    // API returns newest first. Display oldest first.
    messages.reverse().forEach(message => {
        const bubble = document.createElement("div");

        bubble.className =
            message.sender === "me"
                ? "message outgoing"
                : "message incoming";

        const content = document.createElement("div");
        content.textContent = message.content;

        const meta = document.createElement("div");
        meta.className = "message-meta";

        const time = document.createElement("span");
        time.textContent = formatTime(message.timestamp);

        meta.appendChild(time);

        if (message.sender === "me") {
            const status = document.createElement("span");

            status.innerHTML = getStatus(message.status);

            meta.appendChild(status);
        }

        bubble.append(content, meta);
        messagesContainer.appendChild(bubble);
    });

    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}


// Initial load
loadChats();

// Simulate an incoming WhatsApp message
const simulateIncomingButton = document.getElementById(
    "simulateIncomingButton"
);

simulateIncomingButton.addEventListener("click", async () => {
    const sender = prompt("Enter sender phone number (international format):");
    if (!sender) return;

    const message = prompt("Enter the incoming message:");
    if (!message || !message.trim()) return;

    try {
        const response = await fetch("/api/simulate/incoming", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                sender: sender.trim(),
                message: message.trim()
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Simulation failed");
        }

        alert("Incoming message simulated successfully!");

        await loadChats();

    } catch (error) {
        alert(error.message);
        console.error(error);
    }
});

// Listen for live webhook events
const eventSource = new EventSource("/api/events");

eventSource.onmessage = async (event) => {
    try {
        const data = JSON.parse(event.data);

        console.log("Live event received:", data);

        // Refresh conversations
        await loadChats();

        // Refresh the currently selected conversation
        if (selectedChatId !== null) {
            await loadMessages(selectedChatId);
        }

    } catch (error) {
        console.error("Error processing live event:", error);
    }
};

eventSource.onerror = (error) => {
    console.error("SSE connection error:", error);
};