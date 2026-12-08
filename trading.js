// =============================================================
// EMMANUEL'S PAPER-TRADING DESK (demo money only)
// Emmanuel trades a small ($200) practice account with fixed rules,
// using free live crypto prices. No real money, no sign-up.
// Goal: prove (or disprove) a strategy BEFORE paying for any
// prop-firm challenge. If it can't pass here, it won't pass there.
// =============================================================

const TRADE_SETTINGS = {
  startBalance: 200,          // practice dollars (small on purpose, like a real first account)
  symbols: ["BTCUSDT", "ETHUSDT", "SOLUSDT"],
  interval: "1h",             // one candle per hour
  riskPerTrade: 0.01,         // risk 1% of the balance on each trade
  rewardToRisk: 2,            // take profit at 2x the risk
  atrStop: 2,                 // stop loss = 2 x ATR below entry
  maxPositionShare: 0.5,      // never put more than 50% of balance in one trade
  feeRate: 0.001,             // 0.1% fee on entry and on exit (realistic)
  // Prop-firm-style challenge rules
  profitTarget: 0.10,         // pass at +10%
  maxDailyLoss: 0.05,         // fail if you lose 5% in one day
  maxTotalLoss: 0.10,         // fail if equity drops 10% below the start
  checkEveryMinutes: 5,
};

const NAMES = { BTCUSDT: "Bitcoin", ETHUSDT: "Ethereum", SOLUSDT: "Solana" };
const HOUR = 3600 * 1000;

// ---------- Indicators (pure functions, easy to test) ----------
function ema(values, period) {
  const k = 2 / (period + 1); const out = [];
  values.forEach((v, i) => out.push(i === 0 ? v : v * k + out[i - 1] * (1 - k)));
  return out;
}

function atr(candles, period = 14) {
  const tr = candles.map((c, i) => i === 0 ? c.high - c.low :
    Math.max(c.high - c.low, Math.abs(c.high - candles[i - 1].close), Math.abs(c.low - candles[i - 1].close)));
  return ema(tr, period);
}

// The strategy: trade WITH the trend, enter on a pullback bounce.
// Long only when EMA20 > EMA50 (uptrend) and price closes back above EMA20 after dipping below it.
function signalAt(candles, i, e20, e50, a) {
  if (i < 60) return null;
  const c = candles[i], p = candles[i - 1];
  const uptrend = e20[i] > e50[i] && e50[i] > e50[i - 5];
  const bounce = p.close < e20[i - 1] && c.close > e20[i];
  if (!uptrend || !bounce) return null;
  const stop = c.close - TRADE_SETTINGS.atrStop * a[i];
  const target = c.close + TRADE_SETTINGS.rewardToRisk * (c.close - stop);
  return { entry: c.close, stop, target, reason: "Uptrend (EMA20 above EMA50) and price bounced back above EMA20" };
}

// Check one candle against an open position. Stop is checked first (the careful assumption).
function exitFor(pos, c) {
  if (c.low <= pos.stop) return { price: pos.stop, why: "stop loss" };
  if (c.high >= pos.target) return { price: pos.target, why: "take profit" };
  return null;
}

function sizeFor(balance, entry, stop) {
  const riskDollars = balance * TRADE_SETTINGS.riskPerTrade;
  let qty = riskDollars / (entry - stop);
  qty = Math.min(qty, (balance * TRADE_SETTINGS.maxPositionShare) / entry);
  return qty;
}

function pnlOf(pos, exitPrice) {
  const gross = (exitPrice - pos.entry) * pos.qty;
  const fees = (pos.entry + exitPrice) * pos.qty * TRADE_SETTINGS.feeRate;
  return gross - fees;
}

// ---------- Backtest: how would the rules have done on past data? ----------
function backtest(candlesBySymbol) {
  let balance = TRADE_SETTINGS.startBalance, peak = balance, maxDD = 0;
  const trades = [];
  for (const [sym, candles] of Object.entries(candlesBySymbol)) {
    const closes = candles.map((c) => c.close);
    const e20 = ema(closes, 20), e50 = ema(closes, 50), a = atr(candles);
    let pos = null;
    for (let i = 60; i < candles.length; i++) {
      if (pos) {
        const ex = exitFor(pos, candles[i]);
        if (ex) {
          const pnl = pnlOf(pos, ex.price); balance += pnl;
          trades.push({ sym, pnl, why: ex.why });
          peak = Math.max(peak, balance); maxDD = Math.max(maxDD, (peak - balance) / peak);
          pos = null;
        }
        continue;
      }
      const s = signalAt(candles, i, e20, e50, a);
      if (s) pos = { ...s, qty: sizeFor(balance, s.entry, s.stop) };
    }
  }
  const wins = trades.filter((t) => t.pnl > 0).length;
  return {
    trades: trades.length, wins, winRate: trades.length ? wins / trades.length : 0,
    returnPct: (balance - TRADE_SETTINGS.startBalance) / TRADE_SETTINGS.startBalance,
    maxDrawdown: maxDD, endBalance: balance,
  };
}

// ---------- Market data (free, no account, no key) ----------
async function fetchCandles(symbol, limit = 200) {
  const hosts = ["https://data-api.binance.vision", "https://api.binance.com"];
  let lastErr;
  for (const h of hosts) {
    try {
      const res = await fetch(`${h}/api/v3/klines?symbol=${symbol}&interval=${TRADE_SETTINGS.interval}&limit=${limit}`);
      if (!res.ok) throw new Error("price server said " + res.status);
      const rows = await res.json();
      return rows.map((r) => ({ time: r[0], open: +r[1], high: +r[2], low: +r[3], close: +r[4] }));
    } catch (e) { lastErr = e; }
  }
  throw new Error("Couldn't get prices (" + (lastErr?.message || "network") + ")");
}

// ---------- The practice account (saved on this device) ----------
const tstore = {
  get(k, f) { try { const v = localStorage.getItem("emmanuel_trade_" + k); return v === null ? f : JSON.parse(v); } catch { return f; } },
  set(k, v) { try { localStorage.setItem("emmanuel_trade_" + k, JSON.stringify(v)); } catch {} },
};

function freshAccount() {
  return { balance: TRADE_SETTINGS.startBalance, positions: {}, journal: [], lastSignal: {},
    dayKey: kigaliDay(), dayStart: TRADE_SETTINGS.startBalance, status: "active", startedAt: Date.now() };
}
function kigaliDay() { return new Date().toLocaleDateString("en-CA", { timeZone: "Africa/Kigali" }); }
let acct = tstore.get("account", null) || freshAccount();
let tradeTimer = null;
let lastPrices = {};
function saveAcct() { tstore.set("account", acct); }

function equity() {
  let eq = acct.balance;
  for (const [sym, p] of Object.entries(acct.positions)) if (lastPrices[sym]) eq += pnlOf(p, lastPrices[sym]);
  return eq;
}

function checkRules() {
  if (acct.status !== "active") return;
  const eq = equity(), start = TRADE_SETTINGS.startBalance;
  if (acct.dayKey !== kigaliDay()) { acct.dayKey = kigaliDay(); acct.dayStart = acct.balance; }
  if (eq <= start * (1 - TRADE_SETTINGS.maxTotalLoss)) acct.status = "failed: lost 10% in total";
  else if (eq <= acct.dayStart * (1 - TRADE_SETTINGS.maxDailyLoss)) acct.status = "failed: lost 5% in one day";
  else if (acct.balance >= start * (1 + TRADE_SETTINGS.profitTarget) && !Object.keys(acct.positions).length)
    acct.status = "passed: reached the 10% target";
  if (acct.status !== "active") { log(`Challenge ${acct.status}.`); stopAutoTrading(); }
}

function log(text) { if (typeof addMessage === "function") addMessage("system", "Trading desk: " + text); }

// One check: close positions that hit stop/target, then look for new entries.
async function tradingTick() {
  if (acct.status !== "active") return;
  for (const sym of TRADE_SETTINGS.symbols) {
    let candles;
    try { candles = await fetchCandles(sym); } catch (e) { log(e.message); return; }
    lastPrices[sym] = candles[candles.length - 1].close;

    const pos = acct.positions[sym];
    if (pos) {
      for (const c of candles.filter((c) => c.time >= pos.fromTime)) {
        const ex = exitFor(pos, c);
        if (!ex) continue;
        const pnl = pnlOf(pos, ex.price);
        acct.balance += pnl;
        acct.journal.push({ sym, side: "long", entry: pos.entry, exit: ex.price, pnl, why: ex.why,
          reason: pos.reason, opened: pos.opened, closed: c.time });
        delete acct.positions[sym];
        log(`Closed ${NAMES[sym]} at ${ex.why}: ${pnl >= 0 ? "+" : "-"}$${Math.abs(pnl).toFixed(2)}.`);
        break;
      }
    }

    // Look for a new entry on the last FINISHED candle (the last one is still forming)
    if (!acct.positions[sym]) {
      const done = candles.slice(0, -1), i = done.length - 1;
      if (acct.lastSignal[sym] === done[i].time) continue;
      const closes = done.map((c) => c.close);
      const s = signalAt(done, i, ema(closes, 20), ema(closes, 50), atr(done));
      acct.lastSignal[sym] = done[i].time;
      if (s) {
        const qty = sizeFor(acct.balance, s.entry, s.stop);
        acct.positions[sym] = { ...s, qty, opened: Date.now(), fromTime: done[i].time + HOUR };
        log(`Bought ${NAMES[sym]} at $${s.entry.toFixed(2)}, stop $${s.stop.toFixed(2)}, target $${s.target.toFixed(2)}.`);
      }
    }
  }
  checkRules();
  saveAcct();
  renderTradingPanel();
}

function startAutoTrading() {
  if (acct.status !== "active") return "The challenge is over (" + acct.status + "). Say \"reset trading account\" to start a new one.";
  tstore.set("auto", true);
  clearInterval(tradeTimer);
  tradeTimer = setInterval(tradingTick, TRADE_SETTINGS.checkEveryMinutes * 60 * 1000);
  tradingTick();
  return "Practice trading is on. I'll check Bitcoin, Ethereum and Solana every 5 minutes while this app is open, risking 1% per trade with demo money.";
}
function stopAutoTrading() { tstore.set("auto", false); clearInterval(tradeTimer); tradeTimer = null; return "Practice trading is paused."; }

function resetAccount() { stopAutoTrading(); acct = freshAccount(); saveAcct(); renderTradingPanel(); return `New $${TRADE_SETTINGS.startBalance} practice challenge ready. Say "start trading" to begin.`; }

function tradingStats() {
  const j = acct.journal, wins = j.filter((t) => t.pnl > 0).length;
  const days = Math.max(1, Math.round((Date.now() - acct.startedAt) / (24 * HOUR)));
  return { trades: j.length, wins, winRate: j.length ? Math.round((wins / j.length) * 100) : 0,
    pnl: acct.balance - TRADE_SETTINGS.startBalance, open: Object.keys(acct.positions).length, days };
}

function tradingReport() {
  const s = tradingStats();
  return `Day ${s.days} of the practice challenge. Balance $${acct.balance.toFixed(2)}, ` +
    `${s.pnl >= 0 ? "up" : "down"} $${Math.abs(s.pnl).toFixed(2)}. ${s.trades} closed trades, ${s.winRate}% won, ` +
    `${s.open} open now. Status: ${acct.status}. ` +
    (s.trades < 30 ? "That's too few trades to judge the strategy yet; we need at least 30." : "");
}

async function runBacktest() {
  const data = {};
  for (const sym of TRADE_SETTINGS.symbols) data[sym] = await fetchCandles(sym, 1000);
  const r = backtest(data);
  const verdict = r.returnPct > 0 && r.maxDrawdown < TRADE_SETTINGS.maxTotalLoss
    ? "It made money on this period, but past results don't promise future ones." : "It would NOT have passed a challenge on this period.";
  return `Backtest on the last ${Math.round(1000 / 24)} days: ${r.trades} trades, ${Math.round(r.winRate * 100)}% won, ` +
    `${(r.returnPct * 100).toFixed(1)}% return, worst drop ${(r.maxDrawdown * 100).toFixed(1)}%. ${verdict}`;
}

// What the AI brain gets to see, so Arnold can ask about his trading in plain words
function tradingSummary() {
  const s = tradingStats();
  const openList = Object.entries(acct.positions).map(([sym, p]) => `${NAMES[sym]} long from $${p.entry.toFixed(2)} (stop ${p.stop.toFixed(2)}, target ${p.target.toFixed(2)})`).join("; ") || "none";
  const last = acct.journal.slice(-5).map((t) => `${NAMES[t.sym]} ${t.why} ${t.pnl >= 0 ? "+" : ""}${t.pnl.toFixed(2)}`).join("; ") || "none yet";
  return `\nPAPER-TRADING DESK (demo money only, never real money)\n` +
    `- Rules: ${TRADE_SETTINGS.symbols.map((x) => NAMES[x]).join(", ")} on 1-hour candles, long only. Enter when EMA20 is above EMA50 and price bounces back above EMA20. Stop = 2x ATR, target = 2x risk, risk 1% per trade, 0.1% fees.\n` +
    `- Challenge: start $${TRADE_SETTINGS.startBalance}, pass at +10%, fail at -5% in a day or -10% total.\n` +
    `- Now: balance $${acct.balance.toFixed(2)}, ${s.trades} closed trades, win rate ${s.winRate}%, open: ${openList}. Status: ${acct.status}. Auto-trading ${tstore.get("auto", false) ? "on" : "off"}.\n` +
    `- Last trades: ${last}\n` +
    `- As trading coach: be honest. Never promise profits. Most traders and most prop-firm challengers lose. ` +
    `Only suggest paying for a real prop challenge after 2+ months and 30+ demo trades with steady profit inside the rules.\n`;
}

// Voice commands handled right here (no AI needed). Returns null if it's not a trading command.
async function handleTradingCommand(text) {
  const t = text.toLowerCase();
  if (!/trad|backtest|strategy|demo account|practice account/.test(t)) return null;
  if (/backtest|test (the |my )?strategy/.test(t)) {
    try { return await runBacktest(); } catch (e) { return "I couldn't run the backtest: " + e.message; }
  }
  if (/reset|new challenge|start over/.test(t)) return resetAccount();
  if (/(stop|pause) trading/.test(t)) return stopAutoTrading();
  if (/(start|begin|resume) (practice |demo |paper )?trading/.test(t)) return startAutoTrading();
  if (/(trading )?(status|report|how.*(trading|account))/.test(t)) { await tradingTick().catch(() => {}); return tradingReport(); }
  return null; // other trading questions go to the AI brain, which sees tradingSummary()
}

// ---------- Trading panel on screen ----------
function renderTradingPanel() {
  const box = document.getElementById("tradeBody");
  if (!box) return;
  const s = tradingStats(), eq = equity();
  const prog = ((eq - TRADE_SETTINGS.startBalance) / (TRADE_SETTINGS.startBalance * TRADE_SETTINGS.profitTarget)) * 100;
  const open = Object.entries(acct.positions).map(([sym, p]) => {
    const now = lastPrices[sym]; const u = now ? pnlOf(p, now) : 0;
    return `<li>${NAMES[sym]} from $${p.entry.toFixed(2)} · stop ${p.stop.toFixed(2)} · target ${p.target.toFixed(2)} · <b class="${u >= 0 ? "up" : "down"}">${u >= 0 ? "+" : "-"}$${Math.abs(u).toFixed(2)}</b></li>`;
  }).join("") || "<li class='muted'>No open trades</li>";
  const hist = acct.journal.slice(-10).reverse().map((t) =>
    `<li>${NAMES[t.sym]} · ${t.why} · <b class="${t.pnl >= 0 ? "up" : "down"}">${t.pnl >= 0 ? "+" : "-"}$${Math.abs(t.pnl).toFixed(2)}</b></li>`).join("") || "<li class='muted'>No closed trades yet</li>";
  box.innerHTML = `
    <div class="stats">
      <div><span class="muted tiny">Balance</span><b>$${acct.balance.toFixed(2)}</b></div>
      <div><span class="muted tiny">Equity</span><b>$${eq.toFixed(2)}</b></div>
      <div><span class="muted tiny">Win rate</span><b>${s.winRate}% (${s.trades})</b></div>
    </div>
    <div class="muted tiny">Target progress: ${Math.max(0, prog).toFixed(0)}% · Status: ${acct.status} · Auto: ${tstore.get("auto", false) ? "on" : "off"}</div>
    <div class="bar"><i style="width:${Math.min(100, Math.max(0, prog))}%"></i></div>
    <h3>Open</h3><ul class="tlist">${open}</ul>
    <h3>Recent</h3><ul class="tlist">${hist}</ul>`;
}

function initTrading() {
  const btn = document.getElementById("tradeBtn");
  if (btn) btn.onclick = () => { renderTradingPanel(); document.getElementById("trading").showModal(); tradingTick().catch(() => {}); };
  const go = document.getElementById("tradeStart"), stop = document.getElementById("tradeStop"), reset = document.getElementById("tradeReset"), bt = document.getElementById("tradeBacktest");
  if (go) go.onclick = () => log(startAutoTrading());
  if (stop) stop.onclick = () => { log(stopAutoTrading()); renderTradingPanel(); };
  if (reset) reset.onclick = () => { if (confirmReset()) log(resetAccount()); };
  if (bt) bt.onclick = async () => { bt.disabled = true; bt.textContent = "Testing..."; log(await runBacktest().catch((e) => "Backtest failed: " + e.message)); bt.disabled = false; bt.textContent = "Backtest"; };
  if (tstore.get("auto", false) && acct.status === "active") startAutoTrading();
}

// Two taps to reset, so a stray tap doesn't wipe the journal (no browser pop-ups)
let resetArmed = 0;
function confirmReset() {
  const b = document.getElementById("tradeReset");
  if (Date.now() - resetArmed < 4000) { resetArmed = 0; b.textContent = "Reset"; return true; }
  resetArmed = Date.now(); b.textContent = "Tap again to reset"; setTimeout(() => { b.textContent = "Reset"; }, 4000);
  return false;
}

if (typeof module !== "undefined") module.exports = { ema, atr, signalAt, exitFor, sizeFor, pnlOf, backtest, TRADE_SETTINGS };
