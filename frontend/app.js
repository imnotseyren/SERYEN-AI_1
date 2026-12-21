const chatForm = document.getElementById("chat-form");
const messageInput = document.getElementById("message-input");
const messagesContainer = document.getElementById("messages");
const welcomeScreen = document.getElementById("welcome-screen");
const statusText = document.getElementById("status-text");

function createMessage(text, sender) {
    const message = document.createElement("div");
    message.className = `message ${sender}`;

    const content = document.createElement("div");
    content.className = "message-content";
    content.textContent = text;

    message.appendChild(content);
    messagesContainer.appendChild(message);

    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function sendMessage(text) {
    const message = text.trim();

    if (!message) return;

    welcomeScreen.style.display = "none";

    createMessage(message, "user");

    createMessage(
        "The SERYEN API is not connected yet. This is currently the interface preview.",
        "assistant"
    );

    messageInput.value = "";
    messageInput.style.height = "auto";
    messageInput.focus();
}

chatForm.addEventListener("submit", function (event) {
    event.preventDefault();
    sendMessage(messageInput.value);
});

messageInput.addEventListener("input", function () {
    this.style.height = "auto";
    this.style.height = `${this.scrollHeight}px`;
});

document.querySelectorAll(".suggestion-button").forEach(button => {
    button.addEventListener("click", function () {
        const prompt = this.dataset.prompt || this.textContent;
        sendMessage(prompt);
    });
});

document.querySelectorAll(".new-chat-button").forEach(button => {
    button.addEventListener("click", function () {
        messagesContainer.replaceChildren();
        welcomeScreen.style.display = "";
        messageInput.value = "";
        messageInput.focus();
    });
});

if (statusText) {
    statusText.textContent = "Preview mode";
}