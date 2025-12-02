// ==================== CHAT.JS ====================

let socket = null;
let currentRoom = null;
let currentUser = null;

// ==================== INIT CHAT ====================
function initChat(userId, roomId) {
    currentUser = userId;
    currentRoom = roomId;

    // Подключаемся к Socket.IO
    socket = io();

    socket.on('connect', () => {
        console.log('Connected to chat server');
        socket.emit('join', { room: roomId });
    });

    socket.on('disconnect', () => {
        console.log('Disconnected from chat server');
    });

    socket.on('message', (data) => {
        appendMessage(data);
        scrollToBottom();
    });

    socket.on('status', (data) => {
        appendSystemMessage(data.msg);
    });

    // Обработка формы отправки
    const form = document.getElementById('chat-form');
    const input = document.getElementById('chat-input');

    if (form && input) {
        form.addEventListener('submit', (e) => {
            e.preventDefault();
            const message = input.value.trim();

            if (message) {
                socket.emit('message', {
                    room: currentRoom,
                    message: message
                });
                input.value = '';
            }
        });

        // Отправка по Enter
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                form.dispatchEvent(new Event('submit'));
            }
        });
    }

    // Скроллим к последнему сообщению
    scrollToBottom();
}

// ==================== MESSAGES ====================
function appendMessage(data) {
    const container = document.getElementById('chat-messages');
    if (!container) return;

    const isOwn = data.sender.id === currentUser;
    const time = formatTime(data.created_at);

    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isOwn ? 'message-outgoing' : 'message-incoming'}`;
    messageDiv.innerHTML = `
        ${!isOwn ? `<span class="message-sender">${data.sender.username}</span>` : ''}
        <div class="message-text">${escapeHtml(data.content)}</div>
        <span class="message-time">${time}</span>
    `;

    container.appendChild(messageDiv);

    // Анимация появления
    messageDiv.style.opacity = '0';
    messageDiv.style.transform = 'translateY(10px)';
    requestAnimationFrame(() => {
        messageDiv.style.transition = 'all 0.3s ease';
        messageDiv.style.opacity = '1';
        messageDiv.style.transform = 'translateY(0)';
    });
}

function appendSystemMessage(text) {
    const container = document.getElementById('chat-messages');
    if (!container) return;

    const messageDiv = document.createElement('div');
    messageDiv.className = 'message-system';
    messageDiv.textContent = text;
    container.appendChild(messageDiv);
}

function scrollToBottom() {
    const container = document.getElementById('chat-messages');
    if (container) {
        container.scrollTop = container.scrollHeight;
    }
}

// ==================== TYPING INDICATOR ====================
let typingTimeout = null;

function showTyping() {
    socket.emit('typing', { room: currentRoom });
}

function hideTyping() {
    socket.emit('stop_typing', { room: currentRoom });
}

// ==================== UTILITIES ====================
function formatTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleTimeString('ru-RU', {
        hour: '2-digit',
        minute: '2-digit'
    });
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// ==================== CHAT LIST ====================
function initChatList() {
    const chatItems = document.querySelectorAll('.chat-item');

    chatItems.forEach(item => {
        item.addEventListener('click', () => {
            const chatId = item.dataset.chatId;
            window.location.href = `/chat/${chatId}`;
        });
    });
}

// ==================== ONLINE STATUS ====================
function updateOnlineStatus(userId, isOnline) {
    const indicator = document.querySelector(`.online-indicator[data-user="${userId}"]`);
    if (indicator) {
        indicator.classList.toggle('online', isOnline);
    }
}

// ==================== NOTIFICATION SOUND ====================
let notificationSound = null;

function playNotificationSound() {
    if (!notificationSound) {
        notificationSound = new Audio('/static/sounds/notification.mp3');
    }
    notificationSound.play().catch(() => {});
}

// ==================== ADDITIONAL STYLES ====================
const chatStyles = document.createElement('style');
chatStyles.textContent = `
    .message-system {
        text-align: center;
        padding: 8px 16px;
        color: var(--text-muted);
        font-size: 13px;
    }

    .typing-indicator {
        display: flex;
        align-items: center;
        gap: 4px;
        padding: 12px 18px;
        background: var(--bg-glass);
        border-radius: var(--radius-lg);
        width: fit-content;
    }

    .typing-indicator span {
        width: 8px;
        height: 8px;
        background: var(--text-muted);
        border-radius: 50%;
        animation: typing 1.4s infinite;
    }

    .typing-indicator span:nth-child(2) {
        animation-delay: 0.2s;
    }

    .typing-indicator span:nth-child(3) {
        animation-delay: 0.4s;
    }

    @keyframes typing {
        0%, 60%, 100% { transform: translateY(0); }
        30% { transform: translateY(-4px); }
    }

    .online-indicator {
        width: 10px;
        height: 10px;
        border-radius: 50%;
        background: var(--text-muted);
    }

    .online-indicator.online {
        background: #22c55e;
        box-shadow: 0 0 8px rgba(34, 197, 94, 0.5);
    }
`;
document.head.appendChild(chatStyles);