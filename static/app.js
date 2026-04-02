const STORAGE_KEY = "pocket-agent-lab-history-v1";

const state = {
  history: [],
  pending: false,
  trace: [],
  authEnabled: false,
  authenticated: true,
};

const chatLog = document.querySelector("#chatLog");
const tracePanel = document.querySelector("#tracePanel");
const messageInput = document.querySelector("#messageInput");
const composerForm = document.querySelector("#composerForm");
const clearChatButton = document.querySelector("#clearChatButton");
const sendButton = document.querySelector("#sendButton");
const serverStatus = document.querySelector("#serverStatus");
const authBadge = document.querySelector("#authBadge");
const modelBadge = document.querySelector("#modelBadge");
const logoutButton = document.querySelector("#logoutButton");
const messageTemplate = document.querySelector("#messageTemplate");
const authOverlay = document.querySelector("#authOverlay");
const authForm = document.querySelector("#authForm");
const passwordInput = document.querySelector("#passwordInput");
const authError = document.querySelector("#authError");
const loginButton = document.querySelector("#loginButton");

function loadState() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) {
      return;
    }
    const parsed = JSON.parse(raw);
    if (Array.isArray(parsed.history)) {
      state.history = parsed.history.filter(
        (item) =>
          item &&
          typeof item.role === "string" &&
          typeof item.content === "string" &&
          item.content.trim(),
      );
    }
  } catch (error) {
    console.warn("Failed to load history", error);
  }
}

function saveState() {
  localStorage.setItem(
    STORAGE_KEY,
    JSON.stringify({
      history: state.history.slice(-24),
    }),
  );
}

function renderChat() {
  chatLog.innerHTML = "";

  if (state.history.length === 0) {
    appendMessage({
      role: "system",
      content:
        "欢迎来到 Pocket Agent Lab。这里最适合练三件事：问概念、做学习计划、观察工具调用。",
    });
    return;
  }

  state.history.forEach(appendMessage);
}

function appendMessage(message) {
  const fragment = messageTemplate.content.cloneNode(true);
  const article = fragment.querySelector(".message-bubble");
  const roleNode = fragment.querySelector(".message-role");
  const bodyNode = fragment.querySelector(".message-body");

  article.classList.add(message.role);

  const roleMap = {
    user: "你",
    assistant: "Agent",
    system: "系统",
  };

  roleNode.textContent = roleMap[message.role] || message.role;
  bodyNode.textContent = message.content;
  chatLog.appendChild(fragment);
  chatLog.scrollTop = chatLog.scrollHeight;
}

function renderTrace() {
  tracePanel.innerHTML = "";

  if (!state.trace.length) {
    const empty = document.createElement("div");
    empty.className = "trace-empty";
    empty.textContent = "本轮还没有工具调用。你可以先试试一个“做计划”类问题。";
    tracePanel.appendChild(empty);
    return;
  }

  state.trace.forEach((event, index) => {
    const card = document.createElement("article");
    card.className = `trace-card-item ${event.status === "error" ? "error" : ""}`.trim();

    card.innerHTML = `
      <div class="trace-meta">
        <div class="trace-name">工具 ${index + 1}: ${event.name}</div>
        <div class="trace-status">${event.status}</div>
      </div>
      <div>参数</div>
      <pre class="trace-code">${escapeHtml(JSON.stringify(event.arguments, null, 2))}</pre>
      <div>输出</div>
      <pre class="trace-code">${escapeHtml(event.output)}</pre>
    `;

    tracePanel.appendChild(card);
  });
}

function setPending(pending) {
  state.pending = pending;
  sendButton.disabled = pending;
  sendButton.textContent = pending ? "发送中..." : "发送";
}

function renderAuthState() {
  if (!state.authEnabled) {
    authBadge.textContent = "Open access";
    authOverlay.classList.add("hidden");
    logoutButton.classList.add("hidden");
    return;
  }

  if (state.authenticated) {
    authBadge.textContent = "Protected: unlocked";
    authOverlay.classList.add("hidden");
    logoutButton.classList.remove("hidden");
    return;
  }

  authBadge.textContent = "Protected: locked";
  authOverlay.classList.remove("hidden");
  logoutButton.classList.add("hidden");
}

function setAuthError(message) {
  if (!message) {
    authError.textContent = "";
    authError.classList.add("hidden");
    return;
  }
  authError.textContent = message;
  authError.classList.remove("hidden");
}

async function fetchAuthStatus() {
  try {
    const response = await fetch("/api/auth/status");
    if (!response.ok) {
      throw new Error("Auth status check failed");
    }
    const payload = await response.json();
    state.authEnabled = payload.enabled;
    state.authenticated = payload.authenticated;
    renderAuthState();
  } catch (error) {
    console.error(error);
    authBadge.textContent = "Auth check failed";
  }
}

async function loginWithPassword(password) {
  const response = await fetch("/api/auth/login", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ password }),
  });

  const payload = await response.json();
  if (!response.ok) {
    const detail = payload.detail || {};
    throw new Error(detail.message || "Login failed");
  }

  state.authEnabled = payload.enabled;
  state.authenticated = payload.authenticated;
  renderAuthState();
}

async function logout() {
  try {
    await fetch("/api/auth/logout", {
      method: "POST",
    });
  } finally {
    state.authenticated = false;
    renderAuthState();
  }
}

async function fetchHealth() {
  try {
    const response = await fetch("/api/health");
    if (!response.ok) {
      throw new Error("Health check failed");
    }
    const payload = await response.json();
    serverStatus.textContent = "服务已连接";
    modelBadge.textContent = `Model: ${payload.model}`;
    if (payload.auth_enabled) {
      authBadge.textContent = "Protected";
    }
  } catch (error) {
    serverStatus.textContent = "服务连接失败";
    modelBadge.textContent = "请检查后端";
    console.error(error);
  }
}

async function sendMessage(message) {
  if (!message.trim() || state.pending) {
    return;
  }

  if (state.authEnabled && !state.authenticated) {
    renderAuthState();
    passwordInput.focus();
    return;
  }

  const cleanMessage = message.trim();
  const priorHistory = state.history.filter((item) => item.role === "user" || item.role === "assistant");
  state.history.push({
    role: "user",
    content: cleanMessage,
  });
  state.trace = [];
  saveState();
  renderChat();
  renderTrace();
  setPending(true);

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        message: cleanMessage,
        history: priorHistory,
      }),
    });

    const payload = await response.json();
    if (!response.ok) {
      if (response.status === 401) {
        state.authenticated = false;
        renderAuthState();
      }
      const detail = payload.detail || {};
      throw new Error(detail.message || payload.detail || "Request failed");
    }

    state.trace = payload.tool_events || [];
    state.history.push({
      role: "assistant",
      content: payload.reply,
    });
    saveState();
    renderChat();
    renderTrace();
    modelBadge.textContent = `Model: ${payload.model}`;
  } catch (error) {
    state.trace = [];
    state.history.push({
      role: "system",
      content: `请求失败：${error.message}`,
    });
    saveState();
    renderChat();
    renderTrace();
  } finally {
    setPending(false);
  }
}

function clearChat() {
  state.history = [];
  state.trace = [];
  saveState();
  renderChat();
  renderTrace();
}

function escapeHtml(text) {
  return text
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
}

function registerPresets() {
  document.querySelectorAll("[data-preset]").forEach((button) => {
    button.addEventListener("click", () => {
      messageInput.value = button.dataset.preset || "";
      messageInput.focus();
    });
  });
}

function registerServiceWorker() {
  if ("serviceWorker" in navigator) {
    window.addEventListener("load", () => {
      navigator.serviceWorker.register("/sw.js").catch((error) => {
        console.warn("Service worker registration failed", error);
      });
    });
  }
}

composerForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = messageInput.value;
  messageInput.value = "";
  await sendMessage(message);
});

messageInput.addEventListener("keydown", async (event) => {
  if (event.key === "Enter" && event.ctrlKey) {
    event.preventDefault();
    const message = messageInput.value;
    messageInput.value = "";
    await sendMessage(message);
  }
});

clearChatButton.addEventListener("click", clearChat);
logoutButton.addEventListener("click", async () => {
  await logout();
});

authForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const password = passwordInput.value.trim();
  if (!password) {
    setAuthError("请输入访问密码。");
    return;
  }

  loginButton.disabled = true;
  setAuthError("");
  try {
    await loginWithPassword(password);
    passwordInput.value = "";
    setAuthError("");
    messageInput.focus();
  } catch (error) {
    setAuthError(error.message || "登录失败，请重试。");
  } finally {
    loginButton.disabled = false;
  }
});

loadState();
renderChat();
renderTrace();
registerPresets();
registerServiceWorker();
fetchHealth();
fetchAuthStatus();
