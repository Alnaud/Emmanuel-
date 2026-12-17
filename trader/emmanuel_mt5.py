"""
EMMANUEL <-> METATRADER 5 BRIDGE  (DEMO ACCOUNTS ONLY)
======================================================
Runs on your Windows laptop next to MetaTrader 5.
It reads prices from MT5, checks Emmanuel's rules and, in "run" mode,
places small trades on your DEMO account.

Same strategy as Emmanuel's practice desk in the app:
  - Trade WITH the trend (EMA20 above/below EMA50 on 1-hour candles)
  - Enter on a pullback bounce back through EMA20
  - Stop loss = 2 x ATR, take profit = 2 x the risk
  - Risk 1% of the balance per trade, max 1 open trade per pair
  - Stop trading for the day after -5%, stop completely after -10%

Commands (type in the terminal, inside this folder):
  python emmanuel_mt5.py check       -> is MT5 connected? which account?
  python emmanuel_mt5.py scan        -> look for signals now, NO trading
  python emmanuel_mt5.py backtest    -> how would the rules have done on past data?
  python emmanuel_mt5.py run         -> trade the DEMO account, checks every 5 minutes
  python emmanuel_mt5.py status      -> balance, open trades, today's result

Add  --mode blueguardian  to any command to use safer limits for a Blue Guardian 3-Step challenge
(0.5% risk per trade, stop at -3% a day / -6% total, stop when the +8% target is reached).

Gemini (optional): set GEMINI_API_KEY and Emmanuel explains each trade in plain words.
Gemini only EXPLAINS. The rules decide. (Chat AIs are not reliable price predictors.)

This is a learning tool, not financial advice. It refuses to run on a real-money account.
"""
import csv, datetime as dt, json, os, sys, time, traceback

# ----------------------------- SETTINGS -----------------------------
SETTINGS = {
    "symbols": ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD"],  # change to the names your broker uses
    "timeframe": "H1",            # 1-hour candles
    "ema_fast": 20, "ema_slow": 50, "atr_period": 14,
    "atr_stop": 2.0,              # stop loss = 2 x ATR
    "reward_to_risk": 2.0,        # take profit = 2 x the risk
    "risk_per_trade": 0.01,       # risk 1% of balance per trade
    "max_daily_loss": 0.05,       # stop for the day after -5%
    "max_total_loss": 0.10,       # stop completely after -10% from the starting balance
    "allow_shorts": True,         # forex can go down too: mirror rule for downtrends
    "check_every_minutes": 5,
    "trade_hours_utc": None,      # None = all sessions (Tokyo, London, New York). (7, 16) = London only.
    "skip_hours_utc": (21, 22),   # skip the daily rollover (21:00-23:00 UTC = 23:00-01:00 Kigali): spreads jump then.
                                  # Open trades still close by their stop/target at any hour.
    "magic": 240117,              # tag so Emmanuel only touches his own trades
    "gemini_model": "gemini-3.5-flash-lite",
}
# Modes: "demo" = your OANDA demo (default). "blueguardian" = safer limits inside Blue Guardian's
# 3-Step rules (firm fails you at 4% daily / 8% total; Emmanuel stops earlier at 3% / 6%).
MODES = {
    "demo": {},
    "blueguardian": {
        "risk_per_trade": 0.005,      # 0.5% per trade: slower, but much harder to breach
        "max_daily_loss": 0.03,       # firm limit 4% -> Emmanuel stops at 3%
        "max_total_loss": 0.06,       # firm limit 8% -> Emmanuel stops at 6%
        "profit_target": 0.08,        # phase target 8%: stop trading once reached
        "server_hint": "blueguardian",# only allow non-demo accounts whose server name contains this
        "min_day_profit": 0.005,      # firm needs 3+ days with at least +0.5% each (reported, not forced)
    },
}
MODE = "demo"
HERE = os.path.dirname(os.path.abspath(__file__))
JOURNAL = os.path.join(HERE, "journal.csv")
STATE = os.path.join(HERE, "state.json")
STATUS_FILE = os.path.join(HERE, "status.json")   # Emmanuel can read this later


# ----------------------------- INDICATORS (pure, testable) -----------------------------
def ema(values, period):
    k = 2 / (period + 1); out = []
    for i, v in enumerate(values):
        out.append(v if i == 0 else v * k + out[-1] * (1 - k))
    return out

def atr(highs, lows, closes, period=14):
    tr = []
    for i in range(len(closes)):
        if i == 0: tr.append(highs[i] - lows[i])
        else: tr.append(max(highs[i] - lows[i], abs(highs[i] - closes[i - 1]), abs(lows[i] - closes[i - 1])))
    return ema(tr, period)

def signal_at(c, i, e20, e50, a, allow_shorts=True):
    """c = dict of lists (open/high/low/close). Signal is judged on CLOSED candle i."""
    if i < 60: return None
    close, prev = c["close"][i], c["close"][i - 1]
    up = e20[i] > e50[i] and e50[i] > e50[i - 5]
    down = e20[i] < e50[i] and e50[i] < e50[i - 5]
    if up and prev < e20[i - 1] and close > e20[i]:
        stop = close - SETTINGS["atr_stop"] * a[i]
        return {"side": "buy", "entry": close, "stop": stop, "target": close + SETTINGS["reward_to_risk"] * (close - stop),
                "reason": "Uptrend (EMA20 above a rising EMA50) and price bounced back above EMA20"}
    if allow_shorts and down and prev > e20[i - 1] and close < e20[i]:
        stop = close + SETTINGS["atr_stop"] * a[i]
        return {"side": "sell", "entry": close, "stop": stop, "target": close - SETTINGS["reward_to_risk"] * (stop - close),
                "reason": "Downtrend (EMA20 below a falling EMA50) and price dropped back below EMA20"}
    return None

def exit_for(pos, high, low):
    """Stop is checked first (the careful assumption when both are hit in one candle)."""
    if pos["side"] == "buy":
        if low <= pos["stop"]: return pos["stop"], "stop loss"
        if high >= pos["target"]: return pos["target"], "take profit"
    else:
        if high >= pos["stop"]: return pos["stop"], "stop loss"
        if low <= pos["target"]: return pos["target"], "take profit"
    return None

def backtest_candles(c, start_balance=1000.0, spread=0.0, server_offset_h=None):
    """Risk-based backtest in R units (1R = the amount risked). Spread is subtracted on entry."""
    closes = c["close"]; e20 = ema(closes, SETTINGS["ema_fast"]); e50 = ema(closes, SETTINGS["ema_slow"])
    a = atr(c["high"], c["low"], closes, SETTINGS["atr_period"])
    bal, peak, maxdd, trades, pos = start_balance, start_balance, 0.0, [], None
    for i in range(60, len(closes)):
        if pos:
            ex = exit_for(pos, c["high"][i], c["low"][i])
            if ex:
                price, why = ex
                move = (price - pos["entry"]) if pos["side"] == "buy" else (pos["entry"] - price)
                r = (move - spread) / pos["risk"]
                pnl = bal * SETTINGS["risk_per_trade"] * r
                bal += pnl; trades.append({"side": pos["side"], "r": r, "why": why})
                peak = max(peak, bal); maxdd = max(maxdd, (peak - bal) / peak)
                pos = None
            continue
        if server_offset_h is not None and "time" in c:
            close_utc = dt.datetime.fromtimestamp(c["time"][i] + 3600 - server_offset_h * 3600, dt.timezone.utc)
            if not in_session(close_utc.hour): continue
        s = signal_at(c, i, e20, e50, a, SETTINGS["allow_shorts"])
        if s: pos = dict(s, risk=abs(s["entry"] - s["stop"]))
    wins = sum(1 for t in trades if t["r"] > 0)
    return {"trades": len(trades), "wins": wins, "win_rate": wins / len(trades) if trades else 0.0,
            "return_pct": (bal - start_balance) / start_balance, "max_drawdown": maxdd, "end_balance": bal,
            "total_r": sum(t["r"] for t in trades)}

def lot_size(balance, entry, stop, tick_size, tick_value, vol_min, vol_max, vol_step):
    """How many lots so that hitting the stop loses ~risk_per_trade of the balance."""
    risk_money = balance * SETTINGS["risk_per_trade"]
    loss_per_lot = abs(entry - stop) / tick_size * tick_value
    if loss_per_lot <= 0: return 0.0
    lots = risk_money / loss_per_lot
    lots = int(lots / vol_step + 1e-9) * vol_step         # round DOWN to the broker's step
    if lots < vol_min: return 0.0                    # too risky even at the smallest size -> skip
    return round(min(lots, vol_max), 2)


def in_session(hour_utc):
    if hour_utc in (SETTINGS.get("skip_hours_utc") or ()): return False
    hrs = SETTINGS.get("trade_hours_utc")
    if not hrs: return True
    start, end = hrs
    return start <= hour_utc < end if start < end else (hour_utc >= start or hour_utc < end)


# ----------------------------- METATRADER -----------------------------
def set_mode(name):
    global MODE, JOURNAL, STATE, STATUS_FILE
    if name not in MODES: sys.exit(f"Unknown mode '{name}'. Use: {', '.join(MODES)}")
    MODE = name; SETTINGS.update(MODES[name])
    if name != "demo":
        JOURNAL = os.path.join(HERE, f"journal_{name}.csv"); STATE = os.path.join(HERE, f"state_{name}.json"); STATUS_FILE = os.path.join(HERE, f"status_{name}.json")

def connect():
    try:
        import MetaTrader5 as mt5
    except ImportError:
        sys.exit("MetaTrader5 package missing. Run:  pip install MetaTrader5")
    if not mt5.initialize():
        sys.exit(f"Couldn't connect to MetaTrader 5 ({mt5.last_error()}). Is MT5 open and logged in?")
    info = mt5.account_info()
    if info is None:
        sys.exit("MT5 is open but not logged in to an account.")
    if info.trade_mode != mt5.ACCOUNT_TRADE_MODE_DEMO:
        hint = SETTINGS.get("server_hint")
        if not (hint and hint in str(info.server).lower().replace(" ", "")):
            mt5.shutdown()
            sys.exit("SAFETY STOP: this is NOT a demo account. Emmanuel only trades demo accounts"
                     + (f" (or, in {MODE} mode, a server containing '{hint}')." if hint else "."))
    return mt5, info

def server_offset_hours(mt5):
    """MT5 candle times are in the broker's server time. Estimate its UTC offset from a fresh price."""
    for sym in SETTINGS["symbols"]:
        t = mt5.symbol_info_tick(sym)
        if t and abs(t.time - time.time()) < 4 * 3600 + 600:   # only trust a recent price
            off = round((t.time - time.time()) / 3600)
            if abs(off) <= 3: return off
    return 2   # most MT5 servers run on GMT+2 (GMT+3 in summer)

def keep_awake(on=True):
    """Stop Windows from sleeping while Emmanuel runs (no admin needed). The screen may still turn off."""
    try:
        import ctypes
        ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | (ES_SYSTEM_REQUIRED if on else 0))
    except Exception:
        pass

def tf(mt5):
    return {"M15": mt5.TIMEFRAME_M15, "H1": mt5.TIMEFRAME_H1, "H4": mt5.TIMEFRAME_H4, "D1": mt5.TIMEFRAME_D1}[SETTINGS["timeframe"]]

def candles(mt5, symbol, count):
    if not mt5.symbol_select(symbol, True):
        return None
    rates = mt5.copy_rates_from_pos(symbol, tf(mt5), 0, count)
    if rates is None or len(rates) < 80:
        return None
    rates = rates[:-1]   # drop the candle that is still forming
    return {k: [float(r[k]) for r in rates] for k in ("open", "high", "low", "close")} | {"time": [int(r["time"]) for r in rates]}

def my_positions(mt5, symbol=None):
    ps = mt5.positions_get(symbol=symbol) if symbol else mt5.positions_get()
    return [p for p in (ps or []) if p.magic == SETTINGS["magic"]]

def today_closed_pnl(mt5):
    start = dt.datetime.combine(dt.date.today(), dt.time.min)
    deals = mt5.history_deals_get(start, dt.datetime.now() + dt.timedelta(days=1)) or []
    return sum(d.profit + d.commission + d.swap for d in deals if d.magic == SETTINGS["magic"])

def filling_mode(mt5, sym_info):
    fm = sym_info.filling_mode
    if fm & 1: return mt5.ORDER_FILLING_FOK
    if fm & 2: return mt5.ORDER_FILLING_IOC
    return mt5.ORDER_FILLING_RETURN

def place(mt5, symbol, s, balance):
    si = mt5.symbol_info(symbol); tick = mt5.symbol_info_tick(symbol)
    if si is None or tick is None: return None, "no price"
    price = tick.ask if s["side"] == "buy" else tick.bid
    risk = abs(s["entry"] - s["stop"])
    stop = price - risk if s["side"] == "buy" else price + risk
    target = price + SETTINGS["reward_to_risk"] * risk if s["side"] == "buy" else price - SETTINGS["reward_to_risk"] * risk
    lots = lot_size(balance, price, stop, si.trade_tick_size, si.trade_tick_value, si.volume_min, si.volume_max, si.volume_step)
    if lots <= 0: return None, "position would be too big for 1% risk - skipped"
    req = {"action": mt5.TRADE_ACTION_DEAL, "symbol": symbol, "volume": lots,
           "type": mt5.ORDER_TYPE_BUY if s["side"] == "buy" else mt5.ORDER_TYPE_SELL,
           "price": price, "sl": round(stop, si.digits), "tp": round(target, si.digits), "deviation": 20,
           "magic": SETTINGS["magic"], "comment": "Emmanuel demo", "type_time": mt5.ORDER_TIME_GTC,
           "type_filling": filling_mode(mt5, si)}
    res = mt5.order_send(req)
    if res is None or res.retcode != mt5.TRADE_RETCODE_DONE:
        return None, f"order refused ({getattr(res, 'retcode', '?')} {getattr(res, 'comment', mt5.last_error())})"
    return {"lots": lots, "price": price, "stop": stop, "target": target, "ticket": res.order}, "ok"


# ----------------------------- GEMINI (explains only) -----------------------------
def explain(text):
    key = os.environ.get("GEMINI_API_KEY")
    if not key: return None
    try:
        import requests
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{SETTINGS['gemini_model']}:generateContent?key={key}"
        prompt = ("You are Emmanuel, Arnold's assistant. In 2 short sentences, explain this demo trade in plain English "
                  "for a beginner, and remind him it's practice money. Do not predict the future.\n\n" + text)
        r = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=20)
        return r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception:
        return None


# ----------------------------- STATE / JOURNAL -----------------------------
def load_state():
    try: return json.load(open(STATE))
    except Exception: return {}

def save_state(s): json.dump(s, open(STATE, "w"), indent=2)

def journal(row):
    new = not os.path.exists(JOURNAL)
    with open(JOURNAL, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["time", "symbol", "side", "lots", "price", "stop", "target", "reason", "note"])
        if new: w.writeheader()
        w.writerow(row)

def say(msg): print(f"[{dt.datetime.now():%H:%M}] {msg}", flush=True)


# ----------------------------- PHONE NOTIFICATIONS (ntfy, free) -----------------------------
# Set EMMANUEL_NTFY_TOPIC on the laptop (setx EMMANUEL_NTFY_TOPIC "your-secret-topic") and subscribe
# to the same topic in the free ntfy app on your iPhone. Keep the topic secret: anyone who knows it can read it.
def notify(title, msg, tags="chart_with_upwards_trend", priority="default"):
    topic = os.environ.get("EMMANUEL_NTFY_TOPIC")
    if not topic: return
    try:
        import requests
        requests.post(f"https://ntfy.sh/{topic}", data=msg.encode("utf-8"), timeout=10,
                      headers={"Title": title.encode("ascii", "ignore").decode(), "Tags": tags, "Priority": priority})
    except Exception:
        pass   # a missed notification must never stop trading


# ----------------------------- DAILY REPORT (for the morning brief) -----------------------------
# Emmanuel writes report.json here, and also into EMMANUEL_REPORT_DIR if you set it
# (point it at a Google Drive for desktop folder, e.g. G:\My Drive\Emmanuel trading).
# The morning brief reads it from Drive and tells you how the demo is going.
READY_RULES = {          # all must be true before Emmanuel suggests trying real money
    "min_days": 30,          # at least a month of demo trading
    "min_trades": 40,        # enough trades to judge the strategy
    "min_profit_factor": 1.3,# money won / money lost
    "max_drawdown": 0.08,    # worst drop from the peak no bigger than 8%
}

def write_report(mt5, info, st):
    now = dt.datetime.now()
    start = dt.datetime.fromisoformat(st["start_time"])
    deals = [d for d in (mt5.history_deals_get(start, now + dt.timedelta(days=1)) or [])
             if d.magic == SETTINGS["magic"] and d.entry == 1]          # entry 1 = a closing deal
    res = [d.profit + d.commission + d.swap for d in deals]
    wins = [r for r in res if r > 0]; losses = [-r for r in res if r < 0]
    pf = (sum(wins) / sum(losses)) if losses else (None if not wins else 99.0)
    week = sum(r for d, r in zip(deals, res) if dt.datetime.fromtimestamp(d.time) >= now - dt.timedelta(days=7))
    st["peak_equity"] = max(st.get("peak_equity", st["start_balance"]), info.equity)
    st["max_dd"] = max(st.get("max_dd", 0.0), (st["peak_equity"] - info.equity) / st["peak_equity"])
    days = (now - start).days
    checks = {
        f"{READY_RULES['min_days']}+ days of demo": days >= READY_RULES["min_days"],
        f"{READY_RULES['min_trades']}+ closed trades": len(res) >= READY_RULES["min_trades"],
        f"profit factor {READY_RULES['min_profit_factor']}+": pf is not None and pf >= READY_RULES["min_profit_factor"],
        "in profit since start": info.equity > st["start_balance"],
        f"worst drop under {READY_RULES['max_drawdown']:.0%}": st["max_dd"] <= READY_RULES["max_drawdown"],
    }
    rep = {
        "updated": now.isoformat(timespec="seconds"), "account": "DEMO", "currency": info.currency,
        "started": st["start_time"][:10], "days_trading": days,
        "start_balance": round(st["start_balance"], 2), "balance": round(info.balance, 2), "equity": round(info.equity, 2),
        "since_start_pct": round((info.equity - st["start_balance"]) / st["start_balance"] * 100, 2),
        "last_7_days_money": round(week, 2),
        "closed_trades": len(res), "win_rate_pct": round(len(wins) / len(res) * 100) if res else None,
        "profit_factor": round(pf, 2) if pf is not None else None,
        "worst_drop_pct": round(st["max_dd"] * 100, 2),
        "open_trades": len(my_positions(mt5)),
        "ready_checks": checks, "ready_for_small_real_test": all(checks.values()),
        "strategy": f"EMA20/EMA50 trend pullback on 1h candles, {', '.join(SETTINGS['symbols'])}, risk {SETTINGS['risk_per_trade']:.1%} per trade",
    }
    targets = [os.path.join(HERE, "report.json")]
    if os.environ.get("EMMANUEL_REPORT_DIR"):
        os.makedirs(os.environ["EMMANUEL_REPORT_DIR"], exist_ok=True)
        targets.append(os.path.join(os.environ["EMMANUEL_REPORT_DIR"], "emmanuel-trading-report.json"))
    for t in targets:
        with open(t, "w") as f: json.dump(rep, f, indent=2)
    if rep["ready_for_small_real_test"] and not st.get("ready_notified"):
        st["ready_notified"] = True
        notify("Emmanuel: demo goals reached", f"{days} days, {len(res)} trades, {rep['since_start_pct']:+.1f}% since start, "
               f"profit factor {rep['profit_factor']}, worst drop {rep['worst_drop_pct']}%. Ready for a SMALL real test "
               "(about $12-50, money you can afford to lose). Check your morning brief.", tags="trophy", priority="high")
    if now.hour >= 21 and st.get("summary_day") != now.date().isoformat():
        st["summary_day"] = now.date().isoformat()
        missing = [k for k, v in checks.items() if not v]
        notify("Emmanuel: today's trading (demo)",
               f"Balance {info.balance:.2f} {info.currency} ({rep['since_start_pct']:+.1f}% since start). "
               f"Last 7 days {week:+.2f}. {len(res)} trades, win rate {rep['win_rate_pct']}%, worst drop {rep['worst_drop_pct']}%. "
               + ("Ready checks all passed." if not missing else "Still needed: " + ", ".join(missing) + "."), tags="bar_chart")


# ----------------------------- COMMANDS -----------------------------
def cmd_check():
    mt5, info = connect()
    say(f"Connected. Account {info.login} on {info.server} (DEMO). Balance {info.balance:.2f} {info.currency}.")
    for sym in SETTINGS["symbols"]:
        ok = mt5.symbol_select(sym, True)
        say(f"  {sym}: {'found' if ok else 'NOT FOUND - check the name in Market Watch'}")
    mt5.shutdown()

def cmd_scan():
    mt5, info = connect()
    for sym in SETTINGS["symbols"]:
        c = candles(mt5, sym, 300)
        if not c: say(f"{sym}: no data"); continue
        e20, e50 = ema(c["close"], 20), ema(c["close"], 50); a = atr(c["high"], c["low"], c["close"], 14)
        i = len(c["close"]) - 1
        s = signal_at(c, i, e20, e50, a, SETTINGS["allow_shorts"])
        trend = "up" if e20[i] > e50[i] else "down"
        say(f"{sym}: trend {trend}, " + (f"SIGNAL {s['side'].upper()} - {s['reason']}" if s else "no signal right now"))
    mt5.shutdown()

def cmd_backtest():
    mt5, info = connect()
    off = server_offset_hours(mt5)
    hrs = SETTINGS.get("trade_hours_utc")
    say("Backtest on the last ~3000 one-hour candles per pair (includes the spread, not swaps)."
        + (f" New trades {hrs[0]:02d}:00-{hrs[1]:02d}:00 UTC." if hrs else " All sessions, rollover hours skipped."))
    total_r = 0; london_r = 0
    for sym in SETTINGS["symbols"]:
        c = candles(mt5, sym, 3000); si = mt5.symbol_info(sym)
        if not c or si is None: say(f"{sym}: no data"); continue
        spread = si.spread * si.point
        r = backtest_candles(c, 1000.0, spread, off)
        total_r += r["total_r"]
        saved = SETTINGS["trade_hours_utc"]; SETTINGS["trade_hours_utc"] = (7, 16)
        london_r += backtest_candles(c, 1000.0, spread, off)["total_r"]; SETTINGS["trade_hours_utc"] = saved
        say(f"{sym}: {r['trades']} trades, win rate {r['win_rate']:.0%}, return {r['return_pct']:+.1%}, "
            f"worst drop {r['max_drawdown']:.1%}, total {r['total_r']:+.1f}R")
    say(f"All pairs together: {total_r:+.1f}R (1R = the 1% you risk per trade).")
    if not hrs: say(f"For comparison, London session only would have made {london_r:+.1f}R.")
    say("Past results don't guarantee anything. Judge it on months of DEMO trading too.")
    mt5.shutdown()

def cmd_status():
    mt5, info = connect()
    st = load_state()
    pos = my_positions(mt5)
    say(f"Balance {info.balance:.2f}, equity {info.equity:.2f} {info.currency}. Today's closed result: {today_closed_pnl(mt5):+.2f}")
    if st.get("start_balance"):
        say(f"Since start: {(info.equity - st['start_balance']) / st['start_balance']:+.1%}")
    for p in pos:
        say(f"  OPEN {p.symbol} {'BUY' if p.type == 0 else 'SELL'} {p.volume} lots, profit {p.profit:+.2f}")
    if not pos: say("  No open trades.")
    mt5.shutdown()

def cmd_run():
    mt5, info = connect()
    st = load_state()
    st.setdefault("start_balance", info.balance); st.setdefault("last_bar", {})
    st.setdefault("start_time", dt.datetime.now().isoformat(timespec="seconds")); save_state(st)
    keep_awake(True)
    hrs = SETTINGS.get("trade_hours_utc") or (0, 24)
    say(f"Emmanuel is trading account {info.login} on {info.server} in {MODE} mode "
        f"(risk {SETTINGS['risk_per_trade']:.1%}/trade, stops at -{SETTINGS['max_daily_loss']:.0%} a day, -{SETTINGS['max_total_loss']:.0%} total"
        + (", all sessions" if hrs == (0, 24) else f", new trades {hrs[0]:02d}:00-{hrs[1]:02d}:00 UTC") + "). Ctrl+C to stop.")
    while True:
        try:
            info = mt5.account_info()
            if info is None:
                say("Lost connection to MT5, retrying..."); mt5.initialize(); time.sleep(30); continue
            total_dd = (st["start_balance"] - info.equity) / st["start_balance"]
            today = dt.date.today().isoformat()
            if st.get("day") != today:                      # remember where each day started
                st["day"] = today; st["day_start_equity"] = info.equity
                st.setdefault("days", {})[today] = 0.0; save_state(st)
            day = (info.equity - st["day_start_equity"]) / st["start_balance"]   # prop firms measure vs the starting balance
            st["days"][today] = round(day, 4); save_state(st)
            open_now = {p.ticket: p.symbol for p in my_positions(mt5)}
            for ticket, sym_closed in st.get("open_tickets", {}).items():
                if int(ticket) not in open_now:
                    ds = [d for d in (mt5.history_deals_get(position=int(ticket)) or []) if d.entry == 1]
                    pnl = sum(d.profit + d.commission + d.swap for d in ds)
                    notify(f"Emmanuel closed {sym_closed}: {'WIN' if pnl > 0 else 'loss'} {pnl:+.2f}",
                           f"Balance now {info.balance:.2f} {info.currency}.", tags="white_check_mark" if pnl > 0 else "x")
            st["open_tickets"] = {str(k): v for k, v in open_now.items()}; save_state(st)
            status = {"time": dt.datetime.now().isoformat(timespec="seconds"), "balance": info.balance, "equity": info.equity,
                      "open": [{"symbol": p.symbol, "side": "buy" if p.type == 0 else "sell", "lots": p.volume, "profit": p.profit} for p in my_positions(mt5)],
                      "today_pct": day, "since_start_pct": -total_dd, "stopped": None}
            if total_dd >= SETTINGS["max_total_loss"]:
                status["stopped"] = "total loss limit hit - Emmanuel stopped for good"; json.dump(status, open(STATUS_FILE, "w"), indent=2)
                notify("Emmanuel STOPPED: total loss limit", "Demo account fell to the -10% limit. He has stopped for good. Time to review the strategy.", tags="rotating_light", priority="high")
                say(status["stopped"]); break
            target = SETTINGS.get("profit_target")
            if target and -total_dd >= target:
                good_days = sum(1 for v in st["days"].values() if v >= SETTINGS.get("min_day_profit", 0))
                status["stopped"] = f"profit target reached (+{-total_dd:.1%}) - stop and check the phase. Days with +0.5% or more: {good_days}"
                json.dump(status, open(STATUS_FILE, "w"), indent=2); say(status["stopped"]); break
            if day <= -SETTINGS["max_daily_loss"]:
                status["stopped"] = "daily loss limit hit - no new trades today"
                if st.get("daily_stop_notified") != today:
                    st["daily_stop_notified"] = today; save_state(st)
                    notify("Emmanuel paused for today", "Daily loss limit hit. No new trades until tomorrow.", tags="warning")
            elif not in_session(dt.datetime.now(dt.timezone.utc).hour):
                status["waiting"] = "outside trading hours - watching open trades only"
            else:
                for sym in SETTINGS["symbols"]:
                    c = candles(mt5, sym, 300)
                    if not c: continue
                    last_time = c["time"][-1]
                    if st["last_bar"].get(sym) == last_time: continue     # only act once per new candle
                    st["last_bar"][sym] = last_time; save_state(st)
                    if my_positions(mt5, sym): continue                    # one trade per pair
                    e20, e50 = ema(c["close"], 20), ema(c["close"], 50); a = atr(c["high"], c["low"], c["close"], 14)
                    s = signal_at(c, len(c["close"]) - 1, e20, e50, a, SETTINGS["allow_shorts"])
                    if not s: continue
                    done, note = place(mt5, sym, s, info.balance)
                    if done:
                        say(f"{sym}: {s['side'].upper()} {done['lots']} lots at {done['price']}, stop {done['stop']:.5f}, target {done['target']:.5f}")
                        notify(f"Emmanuel opened {s['side'].upper()} {sym}", f"{done['lots']} lots at {done['price']}. Stop {done['stop']:.5f}, target {done['target']:.5f}. {s['reason']}.")
                        why = explain(f"{sym} {s['side']} at {done['price']}, stop {done['stop']:.5f}, target {done['target']:.5f}. Reason: {s['reason']}")
                        if why: say(f"Emmanuel: {why}")
                        journal({"time": dt.datetime.now().isoformat(timespec="seconds"), "symbol": sym, "side": s["side"], "lots": done["lots"],
                                 "price": done["price"], "stop": round(done["stop"], 5), "target": round(done["target"], 5), "reason": s["reason"], "note": why or ""})
                    else:
                        say(f"{sym}: signal but {note}")
            json.dump(status, open(STATUS_FILE, "w"), indent=2)
            try: write_report(mt5, info, st); save_state(st)
            except Exception as e: say(f"Couldn't write the daily report ({e})")
            time.sleep(SETTINGS["check_every_minutes"] * 60)
        except KeyboardInterrupt:
            say("Stopped by you. Open trades keep their stop loss and take profit in MT5."); break
        except Exception:
            # Never die on a hiccup (internet drop, MT5 restart...). Log it, wait, reconnect, carry on.
            with open(os.path.join(HERE, "errors.log"), "a") as f:
                f.write(f"--- {dt.datetime.now().isoformat(timespec='seconds')}\n{traceback.format_exc()}\n")
            say("Something went wrong (saved in errors.log). Retrying in 1 minute...")
            time.sleep(60)
            try: mt5.initialize()
            except Exception: pass
    keep_awake(False)
    mt5.shutdown()

if __name__ == "__main__":
    cmds = {"check": cmd_check, "scan": cmd_scan, "backtest": cmd_backtest, "run": cmd_run, "status": cmd_status}
    args = sys.argv[1:]
    if "--mode" in args:
        i = args.index("--mode"); set_mode(args[i + 1] if i + 1 < len(args) else ""); del args[i:i + 2]
    if not args or args[0] not in cmds:
        print(__doc__); sys.exit(0)
    cmds[args[0]]()
