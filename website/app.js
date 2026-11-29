// NexaDroid Website Interactive Logic

const THEME_KEY = "nexadroid_web_theme";
const htmlEl = document.documentElement;
const themeToggle = document.getElementById("theme-toggle");
const themeIcon = document.getElementById("theme-icon");

function applyTheme(theme) {
  htmlEl.setAttribute("data-theme", theme);
  themeIcon.textContent = theme === "dark" ? "☀" : "☾";
  localStorage.setItem(THEME_KEY, theme);
}

applyTheme(localStorage.getItem(THEME_KEY) || "dark");
themeToggle.addEventListener("click", () => {
  const next = htmlEl.getAttribute("data-theme") === "dark" ? "light" : "dark";
  applyTheme(next);
});

// Neural Particle Canvas
const canvas = document.getElementById("neural-bg");
const ctx = canvas.getContext("2d");
let particles = [];

function resizeCanvas() {
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
  const count = Math.min(48, Math.floor((canvas.width * canvas.height) / 28000));
  particles = Array.from({ length: count }, () => ({
    x: Math.random() * canvas.width,
    y: Math.random() * canvas.height,
    vx: (Math.random() - 0.5) * 0.35,
    vy: (Math.random() - 0.5) * 0.35,
    r: 1.5 + Math.random() * 1.8
  }));
}

function tickCanvas() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  const dark = htmlEl.getAttribute("data-theme") === "dark";
  const dotColor = dark ? "rgba(56, 189, 248, 0.55)" : "rgba(2, 132, 199, 0.4)";
  const lineColor = dark ? "rgba(129, 140, 248, 0.16)" : "rgba(79, 70, 229, 0.12)";

  for (let i = 0; i < particles.length; i++) {
    const p = particles[i];
    p.x += p.vx;
    p.y += p.vy;
    if (p.x < 0 || p.x > canvas.width) p.vx *= -1;
    if (p.y < 0 || p.y > canvas.height) p.vy *= -1;

    ctx.fillStyle = dotColor;
    ctx.beginPath();
    ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
    ctx.fill();

    for (let j = i + 1; j < particles.length; j++) {
      const q = particles[j];
      const dx = p.x - q.x;
      const dy = p.y - q.y;
      if (dx * dx + dy * dy < 15000) {
        ctx.strokeStyle = lineColor;
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(p.x, p.y);
        ctx.lineTo(q.x, q.y);
        ctx.stroke();
      }
    }
  }
  requestAnimationFrame(tickCanvas);
}

window.addEventListener("resize", resizeCanvas);
resizeCanvas();
tickCanvas();

// Hybrid AI Router Simulator
const simInput = document.getElementById("sim-input");
const simRun = document.getElementById("sim-run");
const simOffline = document.getElementById("sim-offline");
const simRouteBadge = document.getElementById("sim-route-badge");
const simLatencyBadge = document.getElementById("sim-latency-badge");
const simReason = document.getElementById("sim-reason");
const simReply = document.getElementById("sim-reply");
const simMeta = document.getElementById("sim-meta");
const simPulse = document.getElementById("sim-pulse");

function runRouterSimulation(query) {
  const q = query.trim();
  if (!q) return;
  const lower = q.toLowerCase();
  const offline = simOffline.checked;
  const isPrivate = lower.includes("private") || lower.includes("invoice") || lower.includes("screen");
  const isComplex =
    q.split(/\s+/).length > 12 ||
    ["analyze", "architect", "strategy", "compare", "explain"].some((k) => lower.includes(k));
  const hasAction = ["open ", "remind", "http", "setting", "message"].some((k) => lower.includes(k));

  let target = "LOCAL";
  let model = "nexa-core-offline";
  let reason = "Fast lightweight query handled locally with semantic memory RAG.";
  let latency = "14 ms • 100% private";

  if (offline) {
    reason = "Offline mode active — answered strictly on-device with zero network traffic.";
    simPulse.style.background = "var(--amber)";
  } else if (isPrivate) {
    reason = "Privacy-sensitive context locked to on-device runtime (never uploaded).";
    simPulse.style.background = "var(--emerald)";
  } else if (isComplex) {
    target = "CLOUD";
    model = "gpt-4o-mini / claude-3.5";
    reason = "Complex reasoning task routed to authorized cloud model with retrieved RAG citations.";
    latency = "420 ms • TLS + RAG";
    simPulse.style.background = "var(--cyan)";
  } else {
    simPulse.style.background = "var(--emerald)";
  }

  simRouteBadge.className = target === "LOCAL" ? "pill pill-emerald" : "pill pill-cyan";
  simRouteBadge.textContent = `${target} • ${model}`;
  simLatencyBadge.textContent = latency;
  simReason.textContent = reason;

  const metaTags = [];
  if (lower.includes("atlas") || lower.includes("remember") || lower.includes("notes")) {
    metaTags.push('<span class="pill pill-violet">Memory: Project Atlas (92%)</span>');
    metaTags.push('<span class="pill pill-cyan">Graph: Atlas -[involves]-> Maya Chen</span>');
    simReply.innerHTML =
      "From your personal memory <strong>Project Atlas</strong>: Meeting with Maya Chen about Kubernetes rollout on Friday at 3 PM.";
  } else if (hasAction) {
    metaTags.push('<span class="pill pill-amber">Action Gate: Confirmation Required</span>');
    simReply.innerHTML =
      "Prepared Android automation intent(s) awaiting your explicit tap in <code>ActionConfirmationDialog</code> before launching.";
  } else if (isPrivate) {
    metaTags.push('<span class="pill pill-emerald">Consent Verified • Local OCR</span>');
    simReply.innerHTML =
      "Extracted invoice metadata on-device ($450.00 due Dec 15). Select highlights to promote to encrypted Long-Term Memory.";
  } else {
    metaTags.push('<span class="pill pill-cyan">Context Window + RAG Ready</span>');
    simReply.innerHTML =
      `Processed "${q.slice(0, 90)}" via <strong>${model}</strong> using hybrid memory synthesis.`;
  }

  simMeta.innerHTML = metaTags.join("");
}

document.querySelectorAll(".sim-presets .chip").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".sim-presets .chip").forEach((c) => c.classList.remove("active"));
    btn.classList.add("active");
    simInput.value = btn.getAttribute("data-prompt");
    runRouterSimulation(simInput.value);
  });
});

simRun.addEventListener("click", () => runRouterSimulation(simInput.value));
simOffline.addEventListener("change", () => runRouterSimulation(simInput.value));
simInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") runRouterSimulation(simInput.value);
});

// 8-Screen Interactive Showcase
const SCREENS = {
  chat: {
    badge: "HOME / AI CHAT",
    title: "Hybrid Conversational Workspace",
    desc: "Streaming AI responses with Memory Citations, Knowledge Graph links, Voice Push-to-Talk with TTS barge-in, Privacy-Sensitive turn lock, and inline Android action confirmations.",
    cards: [
      { label: "Hybrid Core", body: "Displays LOCAL vs CLOUD route, model ID, latency, and token usage per reply." },
      { label: "Voice Barge-In", body: "Tap mic anytime to interrupt TTS playback and speak your next command." },
      { label: "RAG Citations", body: "Shows exact personal memory scores & knowledge graph paths grounding the answer." },
      { label: "Action Cards", body: "Proposed actions open ActionConfirmationDialog before running on Android." }
    ]
  },
  memory: {
    badge: "MEMORY CENTER",
    title: "Short-Term, Long-Term & Knowledge Graph",
    desc: "Inspect 24h ephemeral session context, pinned long-term facts, semantic search hits, and an interactive node-edge Knowledge Graph canvas.",
    cards: [
      { label: "Semantic Vector Search", body: "128-dim normalized embeddings + lexical overlap ranking on-device." },
      { label: "Knowledge Graph", body: "Automatically links People, Projects, Topics, and URLs." },
      { label: "AES-256 Sensitive Notes", body: "Optional Keystore encryption per memory item." },
      { label: "Portable Export", body: "One-tap export to Markdown or JSON via Android Share Sheet." }
    ]
  },
  screen: {
    badge: "SCREEN INTELLIGENCE",
    title: "Explicit-Consent OCR & UI Understanding",
    desc: "Triggers Android MediaProjection OS consent dialog, imports screenshots for ML Kit OCR, or reads armed Accessibility UI elements while skipping password fields.",
    cards: [
      { label: "MediaProjection Service", body: "Foreground notification transparently signals active single-frame capture." },
      { label: "ML Kit On-Device OCR", body: "Extracts text, URLs, emails, dates, and currency amounts offline." },
      { label: "Accessibility Safeguard", body: "Password nodes (isPassword) and excluded packages are never captured." },
      { label: "Selective Memory Save", body: "Choose extracted items via checkboxes to save into Long-Term Memory." }
    ]
  },
  automation: {
    badge: "AUTOMATION CENTER",
    title: "Confirmation-Gated Actions & Workflows",
    desc: "Launch installed apps, jump to Android settings, schedule WorkManager reminders, open websites, draft SMS, inspect notifications, or chain multi-step routines.",
    cards: [
      { label: "Risk Classification", body: "Categorizes actions as LOW, MEDIUM, HIGH, or SENSITIVE." },
      { label: "Multi-Step Workflows", body: "Executes sequential plans with live step status and user gating." },
      { label: "Notification Assistant", body: "Reads & dismisses active notifications when OS Notification Access is granted." },
      { label: "Auditable History", body: "Persists every authorized or blocked action in Room audit_logs." }
    ]
  },
  models: {
    badge: "AI MODEL MANAGER",
    title: "Local GGUF Downloads, Cloud Switching & Telemetry",
    desc: "Manage Qwen 2.5, Llama 3.2, Gemma 2 GGUF downloads with progress & SHA-256 verification, switch OpenAI/Anthropic/Gemini models, and inspect token telemetry.",
    cards: [
      { label: "Built-In NexaCore", body: "Zero-setup offline RAG & intent synthesis always available." },
      { label: "GGUF Download Manager", body: "Streaming OkHttp downloads with progress bars, cancel, and checksum check." },
      { label: "Routing Policies", body: "Switch between AUTO, LOCAL_ONLY, CLOUD_PREFERRED, and OFFLINE." },
      { label: "Usage Analytics", body: "Tracks local vs cloud split, offline fallbacks, tokens, and average ms." }
    ]
  },
  projects: {
    badge: "PROJECT & TASK MANAGER",
    title: "Projects, Tasks & WorkManager Reminders",
    desc: "Organize initiatives by priority, toggle task completion, and attach local 30-minute notification reminders scheduled via WorkManager.",
    cards: [
      { label: "Priority Tracking", body: "LOW, MEDIUM, HIGH, and CRITICAL project prioritization." },
      { label: "Local Notifications", body: "ReminderWorker delivers reliable offline task notifications." },
      { label: "Room Persistence", body: "Projects and tasks cascade cleanly in local SQLite storage." },
      { label: "Backend Sync Ready", body: "Mirrors FastAPI /api/v1/projects endpoints." }
    ]
  },
  privacy: {
    badge: "SETTINGS & PRIVACY",
    title: "Encrypted Keys, Permissions & Data Wipe",
    desc: "Configure Obsidian/Quartz themes, encrypted cloud API keys, Voice TTS rate/pitch, live Android permission toggles, excluded apps, and full device wipe.",
    cards: [
      { label: "Encrypted Key Vault", body: "Keys stored in EncryptedSharedPreferences and masked in UI." },
      { label: "Permission Dashboard", body: "Live checks for Mic, Notifications, Accessibility, Notification Access & Alarms." },
      { label: "Excluded App List", body: "Block sensitive apps from ever being inspected by Screen Intelligence." },
      { label: "Total Local Wipe", body: "Two-step confirmation deletes DB, DataStore, keys, models & cache." }
    ]
  },
  activity: {
    badge: "SYSTEM ACTIVITY DASHBOARD",
    title: "Real-Time Telemetry & Audit Log",
    desc: "Live view of network status, WebSocket connection to FastAPI, memory/screen/project counts, token usage, and auditable event timeline.",
    cards: [
      { label: "Live Sync Status", body: "Shows NETWORK ONLINE / OFFLINE MODE and BACKEND WS LIVE status." },
      { label: "Resource Counters", body: "Real-time counts for memories, screens, projects, AI runs & tokens." },
      { label: "Audit Trail", body: "Timestamped record of every AI route, screen OCR, and device action." },
      { label: "Risk Indicators", body: "Displays confirmation state and risk badge for each recorded event." }
    ]
  }
};

const phoneScreen = document.getElementById("phone-screen-content");

function renderScreen(key) {
  const s = SCREENS[key];
  phoneScreen.innerHTML = `
    <span class="pill pill-cyan">${s.badge}</span>
    <h3 style="margin-top:10px">${s.title}</h3>
    <p style="color:var(--muted);font-size:0.9rem">${s.desc}</p>
    <div class="screen-mock-grid">
      ${s.cards
        .map((c) => `<div class="mock-box"><strong>${c.label}</strong><span>${c.body}</span></div>`)
        .join("")}
    </div>
  `;
}

document.querySelectorAll(".screen-tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    document.querySelectorAll(".screen-tab").forEach((t) => t.classList.remove("active"));
    tab.classList.add("active");
    renderScreen(tab.getAttribute("data-screen"));
  });
});

renderScreen("chat");

// Copy buttons
document.querySelectorAll(".copy-btn").forEach((btn) => {
  btn.addEventListener("click", async () => {
    const text = btn.getAttribute("data-copy");
    try {
      await navigator.clipboard.writeText(text);
      const orig = btn.textContent;
      btn.textContent = "Copied!";
      setTimeout(() => (btn.textContent = orig), 1600);
    } catch {
      btn.textContent = "Select & Copy";
    }
  });
});
