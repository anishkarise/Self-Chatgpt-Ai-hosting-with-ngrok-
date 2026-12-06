// ============================================
// Self ChatGPT - Frontend JavaScript (Debugged)
// ============================================

console.log("🚀 Loading app.js...");

const CONFIG = window.__CONFIG__ || {
    ollamaUrl: "http://localhost:11434",
    defaultModel: "phi3:mini"
};

console.log("✅ Config loaded:", CONFIG);

let state = {
    sessionId: null,
    messages: [],
    isStreaming: false,
    currentSessionId: null
};

// Get DOM elements with error checking
function getEl(id) {
    const el = document.getElementById(id);
    if (!el) console.error(`❌ Element not found: ${id}`);
    return el;
}

const elements = {
    chatForm: getEl("chatForm"),
    messageInput: getEl("messageInput"),
    messagesContainer: getEl("messagesContainer"),
    typingIndicator: getEl("typingIndicator"),
    sendBtn: getEl("sendBtn"),
    newChatBtn: getEl("newChatBtn"),
    modelSelect: getEl("modelSelect"),
    sessionList: getEl("sessionList"),
    temperatureSlider: getEl("temperatureSlider"),
    temperatureValue: getEl("temperatureValue"),
    streamToggle: getEl("streamToggle"),
    statusBadge: getEl("statusBadge")
};

console.log("✅ DOM elements loaded");

// ============================================
// Initialize Application
// ============================================
async function init() {
    console.log("\n🚀 Initializing Self ChatGPT...");
    
    try {
        // Load models first
        await loadModels();
        
        // Check health
        await checkHealth();
        
        // Create a new session
        await createNewSession();
        
        console.log("✅ Initialization complete");
    } catch (error) {
        console.error("❌ Init error:", error);
    }
}

// ============================================
// API Functions
// ============================================
async function loadModels() {
    try {
        console.log("📦 Loading models...");
        const response = await fetch("/api/models");
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        
        const data = await response.json();
        console.log("Models API response:", data);
        
        if (data.models && data.models.length > 0) {
            elements.modelSelect.innerHTML = "";
            data.models.forEach(model => {
                const option = document.createElement("option");
                option.value = model.name;
                option.textContent = model.name;
                if (model.name === CONFIG.defaultModel) {
                    option.selected = true;
                }
                elements.modelSelect.appendChild(option);
            });
            console.log(`✅ Loaded ${data.models.length} model(s)`);
        } else {
            console.warn("⚠️ No models found");
        }
    } catch (error) {
        console.error("❌ Could not load models:", error);
    }
}

async function checkHealth() {
    try {
        const response = await fetch("/api/health");
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        
        const data = await response.json();
        console.log("Health check:", data);
        
        if (elements.statusBadge) {
            if (data.status === "healthy") {
                elements.statusBadge.innerHTML = "<span class='status-dot'></span> Connected";
                elements.statusBadge.style.background = "#22c55e";
            } else {
                elements.statusBadge.innerHTML = "<span class='status-dot'></span> Disconnected";
                elements.statusBadge.style.background = "#ef4444";
            }
        }
    } catch (error) {
        console.error("❌ Health check failed:", error);
    }
}

async function createNewSession() {
    try {
        const response = await fetch("/api/session", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({action: "create"})
        });
        
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        
        const data = await response.json();
        state.sessionId = data.session_id;
        state.currentSessionId = data.session_id;
        state.messages = [];
        
        console.log("✅ Session created:", state.sessionId);
    } catch (error) {
        console.error("❌ Failed to create session:", error);
        // Fallback: use a simple ID
        state.sessionId = "default";
        state.currentSessionId = "default";
    }
}

async function sendMessage(content) {
    if (!content.trim() || state.isStreaming) return;
    
    console.log("📤 Sending message:", content);
    
    // Remove welcome message if present
    const welcomeMsg = elements.messagesContainer.querySelector(".welcome-message");
    if (welcomeMsg) welcomeMsg.remove();
    
    // Add user message
    addMessageToUI("user", content);
    state.messages.push({role: "user", content: content});
    
    // Clear input
    if (elements.messageInput) {
        elements.messageInput.value = "";
    }
    
    // Show typing indicator
    showTyping(true);
    
    try {
        const model = elements.modelSelect ? elements.modelSelect.value : CONFIG.defaultModel;
        console.log("🤖 Using model:", model);
        
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                message: content,
                session_id: state.sessionId,
                model: model,
                temperature: 0.7
            })
        });
        
        console.log("📥 Response status:", response.status);
        
        if (!response.ok) {
            const errorText = await response.text();
            throw new Error(`HTTP ${response.status}: ${errorText}`);
        }
        
        const data = await response.json();
        console.log("✅ Response received:", data.response ? data.response.substring(0, 50) + "..." : "no response");
        
        showTyping(false);
        
        if (data.response) {
            addMessageToUI("assistant", data.response);
            console.log("✅ Message added to UI");
        } else {
            console.warn("⚠️ No response in API data:", data);
            addMessageToUI("assistant", "No response from AI.");
        }
        
    } catch (error) {
        console.error("❌ Chat error:", error);
        showTyping(false);
        addMessageToUI("assistant", `Error: ${error.message}`);
    }
}

// ============================================
// UI Functions
// ============================================
function addMessageToUI(role, content, isStreaming = false) {
    console.log(`➕ Adding ${role} message to UI`);
    
    const messageDiv = document.createElement("div");
    messageDiv.className = `message ${role}-message`;
    
    const header = document.createElement("div");
    header.className = "message-header";
    header.innerHTML = role === "user" ? "👤 You" : "🤖 AI";
    
    const messageContent = document.createElement("div");
    messageContent.className = "message-content";
    messageContent.innerHTML = content;  // Simple text for now
    
    messageDiv.appendChild(header);
    messageDiv.appendChild(messageContent);
    elements.messagesContainer.appendChild(messageDiv);
    
    // Scroll to bottom
    elements.messagesContainer.scrollTop = elements.messagesContainer.scrollHeight;
    
    console.log("✅ Message added");
}

function showTyping(show) {
    state.isStreaming = show;
    
    if (show) {
        if (elements.typingIndicator) {
            elements.typingIndicator.classList.remove("hidden");
        }
        if (elements.sendBtn) {
            elements.sendBtn.disabled = true;
        }
    } else {
        if (elements.typingIndicator) {
            elements.typingIndicator.classList.add("hidden");
        }
        if (elements.sendBtn) {
            elements.sendBtn.disabled = false;
        }
    }
}

// ============================================
// Event Listeners
// ============================================
function setupEventListeners() {
    console.log("🔌 Setting up event listeners...");
    
    // Form submission
    if (elements.chatForm) {
        elements.chatForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const content = elements.messageInput.value.trim();
            if (content) {
                await sendMessage(content);
            }
        });
    }
    
    // Enter to send
    if (elements.messageInput) {
        elements.messageInput.addEventListener("keydown", function(e) {
            if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                elements.chatForm.dispatchEvent(new Event("submit"));
            }
        });
    }
    
    // New chat button
    if (elements.newChatBtn) {
        elements.newChatBtn.addEventListener("click", async () => {
            await createNewSession();
            // Clear messages container
            elements.messagesContainer.innerHTML = `
                <div class="welcome-message">
                    <h2>Welcome to Self ChatGPT</h2>
                    <p>Your personal AI assistant.</p>
                </div>
            `;
        });
    }
    
    console.log("✅ Event listeners set up");
}

// ============================================
// Start the app when DOM is ready
// ============================================
document.addEventListener("DOMContentLoaded", () => {
    console.log("\n🎯 DOM loaded, starting init...");
    setupEventListeners();
    init();
});
