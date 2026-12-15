// =============================================================
// EMMANUEL FOCUS COACH — screen time check-ins
// iPhone Shortcuts opens focus.html?app=tiktok each time you open
// TikTok or Instagram. Emmanuel logs it, shows how today is going,
// and asks: skip it, or go for a set number of minutes?
// iPhone Screen Time does the real blocking (App Limits).
// =============================================================

const FOCUS_SETTINGS = {
  dailyBudgetMinutes: 45,      // total planned minutes per day on these apps
  rememberDays: 30,            // how long the log is kept
  apps: {
    tiktok:    { name: "TikTok",    open: "tiktok://",    web: "https://www.tiktok.com" },
    instagram: { name: "Instagram", open: "instagram://", web: "https://www.instagram.com" },
    youtube:   { name: "YouTube",   open: "youtube://",   web: "https://m.youtube.com" },
    facebook:  { name: "Facebook",  open: "fb://",        web: "https://m.facebook.com" },
    x:         { name: "X",         open: "twitter://",   web: "https://x.com" },
    snapchat:  { name: "Snapchat",  open: "snapchat://",  web: "https://www.snapchat.com" },
  },
};

const fstore = {
  get(key, fallback) {
    try { const v = localStorage.getItem("emmanuel_focus_" + key); return v === null ? fallback : JSON.parse(v); }
    catch { return fallback; }
  },
  set(key, value) { try { localStorage.setItem("emmanuel_focus_" + key, JSON.stringify(value)); } catch {} },
};

function focusAppName(id) { return (FOCUS_SETTINGS.apps[id] || { name: id }).name; }
function focusBudget() { return Number(fstore.get("budget", FOCUS_SETTINGS.dailyBudgetMinutes)); }
function dayKey(t) { return new Date(t).toLocaleDateString("en-CA", { timeZone: "Africa/Kigali" }); }

// Each entry: { t: time, app, choice: "pending" | "skip" | "go", minutes }
function focusLog() {
  const cutoff = Date.now() - FOCUS_SETTINGS.rememberDays * 86400000;
  return fstore.get("log", []).filter((e) => e.t > cutoff);
}
function saveFocusLog(log) { fstore.set("log", log.slice(-2000)); }

function logOpen(app) {
  const log = focusLog();
  const entry = { t: Date.now(), app, choice: "pending", minutes: 0 };
  log.push(entry); saveFocusLog(log);
  return entry.t;
}
function setChoice(t, choice, minutes = 0) {
  const log = focusLog();
  const e = log.find((x) => x.t === t);
  if (e) { e.choice = choice; e.minutes = minutes; saveFocusLog(log); }
}

function dayStats(day = dayKey(Date.now())) {
  const today = focusLog().filter((e) => dayKey(e.t) === day);
  const perApp = {};
  today.forEach((e) => {
    const a = perApp[e.app] || (perApp[e.app] = { opens: 0, minutes: 0, skips: 0 });
    a.opens++; a.minutes += e.minutes || 0; if (e.choice === "skip") a.skips++;
  });
  const minutes = today.reduce((s, e) => s + (e.minutes || 0), 0);
  const skips = today.filter((e) => e.choice === "skip").length;
  return { day, opens: today.length, minutes, skips, perApp, budget: focusBudget() };
}

function weekStats() {
  const days = [];
  for (let i = 6; i >= 0; i--) days.push(dayStats(dayKey(Date.now() - i * 86400000)));
  return days;
}

// Days in a row (ending today or yesterday) where planned minutes stayed inside the budget
function focusStreak() {
  const log = focusLog();
  if (!log.length) return 0;
  const first = dayKey(log[0].t);
  let streak = 0;
  for (let i = 0; i < FOCUS_SETTINGS.rememberDays; i++) {
    const day = dayKey(Date.now() - i * 86400000);
    if (day < first) break;
    if (dayStats(day).minutes <= focusBudget()) streak++; else break;
  }
  return streak;
}

function focusReport() {
  const s = dayStats();
  if (!focusLog().length) {
    return "I haven't logged any check-ins yet. Set up the Shortcuts automations from the README, then each time you open TikTok or Instagram I'll check in with you.";
  }
  const apps = Object.entries(s.perApp).map(([id, a]) => `${focusAppName(id)} ${a.opens} time${a.opens === 1 ? "" : "s"}`).join(", ") || "nothing yet";
  const left = s.budget - s.minutes;
  return `Today you've opened ${apps}. You planned ${s.minutes} of your ${s.budget} minutes` +
    (left >= 0 ? `, so ${left} left.` : `, so you're ${-left} over.`) +
    ` You skipped ${s.skips} time${s.skips === 1 ? "" : "s"}. ` +
    `Streak inside your budget: ${focusStreak()} day${focusStreak() === 1 ? "" : "s"}.`;
}

// Sent to the AI brain so Emmanuel can coach you on your time
function focusSummary() {
  if (!focusLog().length) return "";
  const week = weekStats().map((d) => `${d.day}: ${d.opens} opens, ${d.minutes} min planned, ${d.skips} skips`).join("; ");
  return `\nSCREEN TIME CHECK-INS (logged when Arnold opens distracting apps; planned minutes, not exact usage)\n` +
    `- Daily budget: ${focusBudget()} minutes. ${focusReport()}\n- Last 7 days: ${week}\n` +
    `- As time coach: be kind but direct. Help Arnold protect time for studies, eNkingi and his projects. Suggest real things to do instead of scrolling.\n`;
}

// Voice/typed commands. Returns null if it isn't about screen time.
function handleFocusCommand(text) {
  const t = text.toLowerCase();
  if (!/screen ?time|focus|scroll|tiktok|instagram|distract/.test(t)) return null;
  const budget = t.match(/(budget|limit)[^0-9]*(\d{1,3})/);
  if (budget) {
    fstore.set("budget", Number(budget[2]));
    return `Done. Your daily budget for TikTok, Instagram and the rest is now ${budget[2]} minutes.`;
  }
  if (/how|status|report|today|much|time did/.test(t)) return focusReport();
  return null; // other questions go to the AI brain, which sees focusSummary()
}
