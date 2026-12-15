// =============================================================
// EMMANUEL — Arnold's personal voice assistant
// Free stack: browser speech (listen + talk) + Gemini or Groq free API
// =============================================================

const $ = (id) => document.getElementById(id);
const store = {
  get(key, fallback = null) {
    try { const v = localStorage.getItem("emmanuel_" + key); return v === null ? fallback : JSON.parse(v); }
    catch { return fallback; }
  },
  set(key, value) {
    try { localStorage.setItem("emmanuel_" + key, JSON.stringify(value)); } catch {}
  },
  remove(key) { try { localStorage.removeItem("emmanuel_" + key); } catch {} },
};

const DEFAULT_MODELS = { gemini: "gemini-3.5-flash-lite", groq: "llama-3.3-70b-versatile" };
const WAKE_WORDS = ["emmanuel", "emanuel", "immanuel", "emmanuelle"];
const MAX_HISTORY = 12; // past messages sent to the AI each time

let history = store.get("history", []);
let busy = false;

// ---------- 1. LOCK: only Arnold gets in ----------
async function hash(text) {
  const data = new TextEncoder().encode("emmanuel-salt::" + text);
  const buf = await crypto.subtle.digest("SHA-256", data);
  return Array.from(new Uint8Array(buf)).map((b) => b.toString(16).padStart(2, "0")).join("");
}

function setupLock() {
  const saved = store.get("pinHash");
  $("lockHint").textContent = saved ? "Enter your PIN" : "First time: create a PIN (4+ digits)";
  const tryUnlock = async () => {
    const pin = $("pin").value.trim();
    if (pin.length < 4) { $("lockError").textContent = "PIN must be at least 4 digits"; return; }
    const h = await hash(pin);
    if (!saved) { store.set("pinHash", h); unlock(); return; }
    if (h === saved) unlock();
    else { $("lockError").textContent = "Wrong PIN"; $("pin").value = ""; }
  };
  $("unlockBtn").onclick = tryUnlock;
  $("pin").onkeydown = (e) => { if (e.key === "Enter") tryUnlock(); };
}

function unlock() {
  $("lock").classList.add("hidden");
  $("app").classList.remove("hidden");
  renderHistory();
  if (typeof initTrading === "function") initTrading();
  if (!store.get("apiKey")) {
    addMessage("system", "Welcome, Arnold. Open Settings and paste a free Gemini or Groq API key to wake me up.");
  } else if (history.length === 0) {
    addMessage("bot", "Hi Arnold, I'm Emmanuel. Tap the mic and tell me what you're working on.");
  }
}

// ---------- 2. CHAT DISPLAY ----------
function addMessage(role, text) {
  const div = document.createElement("div");
  div.className = "msg " + role;
  div.textContent = text;
  $("chat").appendChild(div);
  $("chat").scrollTop = $("chat").scrollHeight;
  return div;
}

function renderHistory() {
  $("chat").innerHTML = "";
  history.forEach((m) => addMessage(m.role === "user" ? "user" : "bot", m.text));
}

function setStatus(text) { $("status").textContent = text; }

// ---------- 3. MEMORY ("remember that...") ----------
function getMemories() { return store.get("memories", []); }

function handleMemoryCommand(text) {
  const lower = text.toLowerCase().trim();
  const remember = lower.match(/^(please )?remember (that )?(.+)/);
  if (remember) {
    const fact = text.trim().replace(/^(please )?remember (that )?/i, "");
    const list = getMemories(); list.push(fact); store.set("memories", list);
    return "Got it. I'll remember that " + fact.replace(/[.!]$/, "") + ".";
  }
  if (/what do you remember|what have you remembered/.test(lower)) {
    const list = getMemories();
    return list.length ? "Here's what I remember: " + list.join(". ") + "." : "I don't have any saved notes yet.";
  }
  if (/^forget everything/.test(lower)) {
    store.set("memories", []);
    return "Done. I've cleared all my saved notes.";
  }
  return null;
}

function renderMemory() {
  const ul = $("memoryList"); ul.innerHTML = "";
  const list = getMemories();
  if (!list.length) { ul.innerHTML = "<li class='muted'>Nothing saved yet.</li>"; return; }
  list.forEach((m, i) => {
    const li = document.createElement("li");
    li.textContent = m + " ";
    const x = document.createElement("button");
    x.type = "button"; x.className = "ghost"; x.textContent = "x"; x.style.padding = "2px 8px";
    x.onclick = () => { list.splice(i, 1); store.set("memories", list); renderMemory(); };
    li.appendChild(x); ul.appendChild(li);
  });
}

// ---------- 4. THE BRAIN (free AI APIs) ----------
function systemPrompt() {
  const now = new Date().toLocaleString("en-GB", { timeZone: "Africa/Kigali", dateStyle: "full", timeStyle: "short" });
  const mem = getMemories();
  return `${PERSONALITY}\n\nCurrent date and time in Kigali: ${now}\n\n${KNOWLEDGE}` +
    (mem.length ? `\nTHINGS ARNOLD ASKED YOU TO REMEMBER\n- ${mem.join("\n- ")}\n` : "") +
    (typeof tradingSummary === "function" ? tradingSummary() : "") +
    (typeof focusSummary === "function" ? focusSummary() : "");
}

async function askBrain(userText) {
  const provider = store.get("provider", "gemini");
  const key = store.get("apiKey");
  // Ignore anything in the Model box that isn't a real model name (e.g. "gemini api")
  const typed = (store.get("model") || "").trim();
  const model = /^[a-z0-9][a-z0-9._\/-]*$/i.test(typed) ? typed : DEFAULT_MODELS[provider];
  if (!key) throw new Error("No API key yet. Open Settings and paste your free key.");
  const recent = history.slice(-MAX_HISTORY);

  if (provider === "gemini") {
    const url = `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(model)}:generateContent`;
    const contents = recent.map((m) => ({ role: m.role === "user" ? "user" : "model", parts: [{ text: m.text }] }));
    contents.push({ role: "user", parts: [{ text: userText }] });
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", "x-goog-api-key": key },
      body: JSON.stringify({
        systemInstruction: { parts: [{ text: systemPrompt() }] },
        contents,
        generationConfig: { temperature: 0.7, maxOutputTokens: 600 },
      }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data?.error?.message || "Gemini error " + res.status);
    return data?.candidates?.[0]?.content?.parts?.map((p) => p.text).join("") || "Sorry, I got an empty answer.";
  }

  // Groq (OpenAI-style API)
  const messages = [{ role: "system", content: systemPrompt() }]
    .concat(recent.map((m) => ({ role: m.role === "user" ? "user" : "assistant", content: m.text })))
    .concat([{ role: "user", content: userText }]);
  const res = await fetch("https://api.groq.com/openai/v1/chat/completions", {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: "Bearer " + key },
    body: JSON.stringify({ model, messages, temperature: 0.7, max_tokens: 600 }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data?.error?.message || "Groq error " + res.status);
  return data?.choices?.[0]?.message?.content || "Sorry, I got an empty answer.";
}

// ---------- 5. HANDLE A REQUEST ----------
async function handle(userText) {
  userText = userText.trim();
  if (!userText || busy) return;
  busy = true;
  addMessage("user", userText);

  let answer = handleMemoryCommand(userText);
  if (!answer && typeof handleFocusCommand === "function") answer = handleFocusCommand(userText);
  if (!answer && typeof handleTradingCommand === "function") {
    setStatus("Checking the trading desk...");
    try { answer = await handleTradingCommand(userText); } catch (err) { answer = "Trading desk problem: " + err.message; }
  }
  if (!answer) {
    const thinking = addMessage("bot", "...");
    setStatus("Thinking...");
    try { answer = await askBrain(userText); }
    catch (err) { answer = "I hit a problem: " + err.message; }
    thinking.remove();
  }
  addMessage("bot", answer);
  history.push({ role: "user", text: userText }, { role: "bot", text: answer });
  history = history.slice(-40);
  store.set("history", history);
  busy = false;
  speak(answer);
}

// ---------- 6. VOICE OUT (free, built into the browser) ----------
function cleanForSpeech(text) {
  return text.replace(/[*#_`>|]/g, "").replace(/\[(.*?)\]\(.*?\)/g, "$1").replace(/https?:\/\/\S+/g, "the link");
}

function speak(text) {
  if (!store.get("speak", true) || !("speechSynthesis" in window)) { afterSpeaking(); return; }
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(cleanForSpeech(text));
  const voiceName = store.get("voice");
  const v = speechSynthesis.getVoices().find((x) => x.name === voiceName);
  if (v) u.voice = v;
  u.rate = Number(store.get("rate", 1));
  setStatus("Speaking...");
  u.onend = afterSpeaking;
  u.onerror = afterSpeaking;
  pauseListening();
  speechSynthesis.speak(u);
}

function afterSpeaking() {
  setStatus(wakeMode ? 'Listening for "Hey Emmanuel"...' : "Tap the mic and talk");
  if (wakeMode) startListening();
}

function loadVoices() {
  const sel = $("voice"); sel.innerHTML = "";
  const voices = speechSynthesis.getVoices();
  voices.filter((v) => /^en|^fr|^rw/i.test(v.lang)).forEach((v) => {
    const o = document.createElement("option");
    o.value = v.name; o.textContent = `${v.name} (${v.lang})`;
    sel.appendChild(o);
  });
  const saved = store.get("voice");
  if (saved) sel.value = saved;
}

// ---------- 7. VOICE IN (free, built into Chrome) ----------
const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
let recognizer = null;
let listening = false;
let wakeMode = false;

function makeRecognizer() {
  const r = new SR();
  r.lang = "en-US";
  r.interimResults = false;
  r.continuous = wakeMode;
  r.onresult = (e) => {
    const text = e.results[e.results.length - 1][0].transcript;
    if (!wakeMode) { stopListening(); handle(text); return; }
    const lower = text.toLowerCase();
    const hit = WAKE_WORDS.find((w) => lower.includes(w));
    if (!hit) return; // ignore talk that isn't for Emmanuel
    const command = text.slice(lower.indexOf(hit) + hit.length).replace(/^[\s,.!?]+/, "");
    if (command.length > 1) handle(command);
    else { speak("Yes, Arnold?"); }
  };
  r.onerror = (e) => {
    if (e.error === "not-allowed") { setStatus("Microphone blocked. Allow mic access in your browser."); wakeMode = false; $("wakeToggle").checked = false; }
  };
  r.onend = () => {
    listening = false; $("micBtn").classList.remove("listening");
    if (wakeMode && !busy && !speechSynthesis.speaking) setTimeout(startListening, 300);
    else if (!wakeMode) setStatus("Tap the mic and talk");
  };
  return r;
}

function startListening() {
  if (!SR) { setStatus("Voice input isn't available here. Try a normal Safari tab, or type instead."); return; }
  if (listening) return;
  recognizer = makeRecognizer();
  try {
    recognizer.start(); listening = true;
    $("micBtn").classList.add("listening");
    setStatus(wakeMode ? 'Listening for "Hey Emmanuel"...' : "Listening...");
  } catch {}
}

function stopListening() { if (recognizer) { try { recognizer.stop(); } catch {} } }
function pauseListening() { if (recognizer) { try { recognizer.abort(); } catch {} } listening = false; $("micBtn").classList.remove("listening"); }

// ---------- 8. SETTINGS ----------
function openSettings() {
  $("provider").value = store.get("provider", "gemini");
  $("apiKey").value = store.get("apiKey", "");
  $("model").value = store.get("model", "");
  $("rate").value = store.get("rate", 1);
  $("speakToggle").checked = store.get("speak", true);
  $("newPin").value = "";
  loadVoices();
  $("settings").showModal();
}

async function saveSettings() {
  store.set("provider", $("provider").value);
  store.set("apiKey", $("apiKey").value.trim());
  store.set("model", $("model").value.trim());
  store.set("voice", $("voice").value);
  store.set("rate", $("rate").value);
  store.set("speak", $("speakToggle").checked);
  const np = $("newPin").value.trim();
  if (np.length >= 4) store.set("pinHash", await hash(np));
  addMessage("system", "Settings saved.");
}

// ---------- 9. WIRE IT UP ----------
$("micBtn").onclick = () => {
  speechSynthesis.cancel();
  if (listening) { pauseListening(); setStatus("Tap the mic and talk"); }
  else startListening();
};
$("wakeToggle").onchange = (e) => {
  wakeMode = e.target.checked;
  pauseListening();
  if (wakeMode) startListening(); else setStatus("Tap the mic and talk");
};
$("textForm").onsubmit = (e) => { e.preventDefault(); handle($("textInput").value); $("textInput").value = ""; };
$("settingsBtn").onclick = openSettings;
$("focusBtn").onclick = () => { location.href = "focus.html"; };
$("saveSettings").onclick = () => { saveSettings(); };
$("memoryBtn").onclick = () => { renderMemory(); $("memory").showModal(); };
$("clearMemory").onclick = () => { store.set("memories", []); renderMemory(); };
if ("speechSynthesis" in window) speechSynthesis.onvoiceschanged = loadVoices;
if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});

setupLock();
