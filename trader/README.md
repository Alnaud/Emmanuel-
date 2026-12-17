# Emmanuel + MetaTrader 5 (demo only)

This small program runs on your **Windows laptop** next to MetaTrader 5. It reads prices, checks Emmanuel's rules, and trades your **OANDA demo account**. It refuses to run on a real-money account.

> **Python version:** the `MetaTrader5` package works with Python 3.12–3.14, not 3.15. If you have 3.15, also install 3.13 with `py install 3.13`, then use `py -3.13` instead of `python` and `py -3.13 -m pip` instead of `pip`. `start_emmanuel.bat` picks 3.13 by itself.

## One-time setup (about 10 minutes)

1. **Install Python.** Go to python.org/downloads, download Python 3.12 for Windows, and run it. **Tick "Add python.exe to PATH"** on the first screen, then click Install Now.
2. **Get this folder.** On GitHub, open the `Emmanuel-` repo → green **Code** button → **Download ZIP**. Unzip it and open the `trader` folder.
3. **Open a terminal in the folder.** In the `trader` folder, click the address bar, type `cmd`, and press Enter.
4. **Install the two packages:**
   ```
   pip install -r requirements.txt
   ```
5. **Optional: let Gemini explain trades.** Paste your key (it stays on your laptop):
   ```
   setx GEMINI_API_KEY "your-key-here"
   ```
   Close the terminal and open a new one after this.

## Make him fully automatic (do this once)

1. **In MetaTrader 5:** log in to your OANDA demo with **"Save password" ticked**. Go to **Tools → Options → Expert Advisors**, tick **Allow algorithmic trading**, and make sure the **Algo Trading** button at the top is green.
2. **Test first.** In the `trader` folder terminal, run `python emmanuel_mt5.py check`, then `python emmanuel_mt5.py backtest`.
3. **Turn on autostart:** double-click **`autostart_on.bat`**. From now on, Emmanuel starts by himself 2 minutes after you sign in to Windows. He opens MetaTrader 5 if it's closed.
4. **Start him now:** double-click **`start_emmanuel.bat`**. A black window opens. Leave it open (you can minimise it). If he ever stops, it restarts him after 2 minutes.

To stop him: close the black window. To stop autostart: double-click `autostart_off.bat`.

**What he does on his own:**
- Trades **all sessions**: Tokyo, London and New York. He only skips the daily rollover, 23:00–01:00 Kigali time, when spreads jump. Open trades still close at their stop loss or take profit at any hour, because MT5 holds them on OANDA's server.
- Keeps the laptop from going to sleep while he runs (the screen can still switch off).
- If the internet drops or MT5 hiccups, he writes it in `errors.log`, waits a minute, and carries on.
- Forex is closed on weekends, so he just waits.

**The one limit:** he runs on the laptop, so **the laptop must be on and online**. If it's off or offline, he can't open new trades. Trades that are already open are still protected, because the stop loss and take profit live on OANDA's server. To run 24/7 without your laptop you'd need a cloud computer (a Windows VPS, about $10–15 a month). That's only worth paying for after the demo proves itself.

## Manual commands

| Command | What it does |
|---|---|
| `python emmanuel_mt5.py check` | Is MT5 connected? Are the pairs found? |
| `python emmanuel_mt5.py backtest` | How the rules did on the last ~3000 hours, compared with London only |
| `python emmanuel_mt5.py scan` | Any signals right now? (no trading) |
| `python emmanuel_mt5.py run` | Trade the demo account in this window |
| `python emmanuel_mt5.py status` | Balance, open trades, today's result |

To trade the London session only, set `"trade_hours_utc": (7, 16)` in `SETTINGS`.

## The rules (same as the practice desk in the app)

- 1-hour candles on EURUSD, GBPUSD, USDJPY and Gold (XAUUSD)
- Trade with the trend (EMA20 vs EMA50), enter when price bounces back through EMA20
- All sessions, skipping the daily rollover (21:00–23:00 UTC)
- Stop loss 2 × ATR, take profit 2 × the risk, **risk 1% per trade**, one trade per pair
- No new trades after **−5% in a day**; stops for good at **−10%** from the start

Change them in `SETTINGS` at the top of `emmanuel_mt5.py`. If `check` says a pair is NOT FOUND, your broker uses a different name (for example `EURUSD.sml`): copy the exact name from MT5's Market Watch into `symbols`.

## Files it creates

- `journal.csv`: every trade with the reason (open it in Excel or Google Sheets)
- `status.json`: the latest balance and open trades. Emmanuel on your phone will read this in the next step.

## Be honest with yourself

Gemini only **explains** trades. The rules decide, and no AI reliably predicts prices. Judge this on **2+ months and 30+ demo trades**. Most retail forex traders lose money. Never move to real money unless the demo results stay good for a long time, and only with money you can afford to lose. This is a learning project, not financial advice.

## Blue Guardian mode (for a cheap prop challenge, later)

Add `--mode blueguardian` to any command, for example:

```
python emmanuel_mt5.py run --mode blueguardian
```

It uses safer limits than Blue Guardian's 3-Step rules, so Emmanuel stops **before** the firm would fail you:

| | Blue Guardian fails you at | Emmanuel stops at |
|---|---|---|
| Loss in one day | 4% | **3%** |
| Total loss | 8% | **6%** |
| Risk per trade | – | **0.5%** |
| Profit target | 8% per phase | **stops trading at +8%** so you can check the phase |

It also counts the days with at least +0.5% profit (the firm needs 3 per phase) and keeps its own `journal_blueguardian.csv`.

Safety: it still refuses real-money accounts. In this mode it only accepts a non-demo account if the MT5 server name contains "BlueGuardian".

**Don't buy a challenge yet.** First run Blue Guardian mode on your OANDA demo for at least a month. If it can't pass these rules there, it won't pass them on a paid challenge.

## Daily trading report in your morning brief

Every few minutes Emmanuel writes a small report (balance, win rate, profit factor, worst drop, and whether he's ready for a small real-money test). Your morning brief reads it from Google Drive and tells you how the demo is going.

One-time setup on the laptop (about 10 minutes):

1. Install **Google Drive for desktop** (free): https://www.google.com/drive/download/ and sign in with **mugishaarnold12@gmail.com**.
2. In File Explorer, open **Google Drive (G:) → My Drive** and make a folder called **Emmanuel trading**.
3. Open a terminal and run (change `G:` if your Drive letter is different):
   ```
   setx EMMANUEL_REPORT_DIR "G:\My Drive\Emmanuel trading"
   ```
4. Close the black Emmanuel window and double-click `start_emmanuel.bat` again.

Within a few minutes, `emmanuel-trading-report.json` appears in that Drive folder.

**When does he say "ready for real money"?** Only when all of these are true: 30+ days of demo, 40+ closed trades, profit factor 1.3+, in profit since the start, and the worst drop under 8%. Even then, start tiny (a ~$12 prop challenge or $20–50 real), and only add more after a couple of months of real profit. Never put in money you can't afford to lose.

## Phone notifications (free, ntfy)

Emmanuel can ping your iPhone when he opens or closes a trade, when he pauses after a bad day, with a short summary every evening after 21:00, and once when the demo goals are reached.

1. On your iPhone, install **ntfy** from the App Store (free) and allow notifications.
2. In ntfy, tap **+** and subscribe to your secret topic (Claude gave it to you in the chat; it is not written here because this repo is public).
3. On the laptop, in a terminal: `setx EMMANUEL_NTFY_TOPIC "your-secret-topic"`, then close the black Emmanuel window and double-click `start_emmanuel.bat` again.
