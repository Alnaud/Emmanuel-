# Emmanuel + MetaTrader 5 (demo only)

This small program runs on your **Windows laptop** next to MetaTrader 5. It reads prices, checks Emmanuel's rules, and trades your **OANDA demo account**. It refuses to run on a real-money account.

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

## Every time

Keep **MetaTrader 5 open and logged in** to your OANDA demo account. Then, in the terminal:

| Command | What it does |
|---|---|
| `python emmanuel_mt5.py check` | Is MT5 connected? Are the pairs found? **Run this first.** |
| `python emmanuel_mt5.py backtest` | How the rules did on the last ~3000 hours of data |
| `python emmanuel_mt5.py scan` | Any signals right now? (no trading) |
| `python emmanuel_mt5.py run` | Trade the demo account. Leave the window open. Ctrl+C stops it. |
| `python emmanuel_mt5.py status` | Balance, open trades, today's result |

In MetaTrader, go to **Tools → Options → Expert Advisors** and tick **Allow algorithmic trading**, and make sure the **Algo Trading** button at the top is green. Otherwise MT5 refuses the orders.

## The rules (same as the practice desk in the app)

- 1-hour candles on EURUSD, GBPUSD, USDJPY and Gold (XAUUSD)
- Trade with the trend (EMA20 vs EMA50), enter when price bounces back through EMA20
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
