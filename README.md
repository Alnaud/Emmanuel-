# Emmanuel — Arnold's personal voice assistant

Emmanuel listens to you, thinks with a free AI, and talks back. It knows your projects (eNkingi, NutriKeya, HomeMarket, kids reels), remembers what you tell it, and is locked with your PIN so it's yours only. It runs on your phone and laptop, and costs nothing.

## How it works

| Part | What it uses | Cost |
| --- | --- | --- |
| Ears (speech to text) | Safari's built-in speech recognition (iPhone) or Chrome's (laptop) | Free |
| Brain | Google Gemini or Groq free API | Free (daily limits) |
| Voice (text to speech) | Your phone's built-in voices | Free |
| Knowledge | `knowledge.js` (your profile and projects) | Free |
| Memory | Saved on your device ("remember that...") | Free |
| Lock | A PIN, stored as a hash on your device | Free |

## Files

- `index.html` — the screens (lock, chat, settings, memory)
- `style.css` — the look
- `app.js` — everything Emmanuel does (lock, listening, AI, speaking, memory)
- `knowledge.js` — **edit this** to teach Emmanuel about you and your projects
- `manifest.json`, `sw.js`, `icon.svg` — make it installable on your phone

## Step 1: Get a free API key (5 minutes)

**Option A — Gemini (recommended to start)**
1. Go to https://aistudio.google.com and sign in with Google.
2. Click **Get API key** → **Create API key**.
3. Copy it.

**Option B — Groq (very fast, also free)**
1. Go to https://console.groq.com and sign up.
2. Open **API Keys** → **Create API Key**, and copy it.

Free tiers have daily limits that reset every day. Emmanuel uses **gemini-3.5-flash-lite** by default, which gives about **500 questions a day** (15 a minute) for free. Bigger models like gemini-3.8-flash give only about 20 a day, so leave the Model box empty unless you have a reason. If you run out, switch to Groq in Settings. Your exact limits are on the **Rate limits** page in AI Studio.

## Step 2: Try it on your laptop

The microphone only works over `https://` or on `localhost`, so open it through a tiny local server:

```bash
cd emmanuel
python -m http.server 8000
```

Then open **http://localhost:8000** in **Chrome**.

1. Create your PIN (4+ digits).
2. Open **Settings**, choose Gemini or Groq, paste your key, press **Save**.
3. Tap the mic and say: "What should I focus on for eNkingi this week?"

## Step 3: Put it online for free (GitHub Pages)

The code is already in your repo, `Alnaud/Emmanuel-`.

1. In the repo go to **Settings → Pages**, set **Source: Deploy from a branch**, branch `main`, folder `/ (root)`, and **Save**.
2. After a minute or two your app is at **https://alnaud.github.io/Emmanuel-/**

Your API key is **not** in the code. It's typed into Settings and saved only on your device, and the PIN keeps others out of the app on your phone.

## Step 4: Install it on your iPhone

Use **Safari** for this step. Chrome on iPhone can't add it as an app.

1. Open **https://alnaud.github.io/Emmanuel-/** in **Safari**.
2. Tap the **Share** button (the square with an arrow pointing up) at the bottom.
3. Scroll down and tap **Add to Home Screen**, then **Add**.
4. Open Emmanuel from your home screen, create your PIN, and add your key in Settings.
5. When it asks for the microphone, tap **Allow**.

**iPhone tips**
- Voice input on iPhone is less reliable than on a laptop. If the mic doesn't pick you up, type instead. Emmanuel still answers out loud.
- If the mic never works from the home-screen icon, open the same link in a normal Safari tab. Speech recognition works more reliably there.
- Turn off silent mode (the switch on the side) and turn up the volume, or you won't hear the answers.

## Talking to Emmanuel

- **Tap the mic**, speak, and it answers out loud.
- **"Hey Emmanuel" mode**: tick *Listen for "Hey Emmanuel"* and it waits for its name. Say "Hey Emmanuel, what's my plan for today?" On iPhone this is the weakest part: it works only with the app open on screen, stops when the screen locks, and may miss its name. Tapping the mic is more reliable.
- **Memory**:
  - "Emmanuel, remember that my ALU exams start on 15 January."
  - "What do you remember?"
  - "Forget everything."
- **Type** in the box at the bottom when you can't talk.

## Teaching Emmanuel about you

Open `knowledge.js` and edit the text. Add new projects, goals, deadlines or anything you want it to always know. Keep it short and true. Change `PERSONALITY` in the same file if you want a different tone.

## What it can't do yet (next steps)

Build these one at a time with Claude Code when the basics work:

1. **Voice that recognises only you.** Right now the PIN is the lock. Real speaker recognition needs a small Python server (for example with the free `resemblyzer` library).
2. **Always-on wake word in the background.** Phones don't let web apps listen while locked. That needs a native iPhone app (for example with Swift, or React Native + Picovoice Porcupine's free tier). Note that publishing iPhone apps needs a Mac and an Apple Developer account.
3. **Better voices.** The free built-in voices are OK. A nicer free option is Piper TTS running on a small server.
4. **Actions.** Let Emmanuel add events to Google Calendar, read your eNkingi orders from Supabase, or send WhatsApp reminders.
5. **Talk to Claude too.** Add Claude as a third "brain" in Settings using the Claude API (paid per use, so keep it optional).

## If something goes wrong

| Problem | Fix |
| --- | --- |
| "Microphone blocked" | On iPhone: iPhone **Settings → Safari → Microphone** → Ask or Allow. Or in Safari tap **aA → Website Settings → Microphone → Allow**. Make sure the link starts with https |
| "API key not valid" | Re-copy the key into Settings, no extra spaces |
| "Quota exceeded" / "rate limit" | Free limit reached for today; switch provider in Settings |
| "model not found" | The default model name changed; put a current model name in Settings → Model (check AI Studio or Groq's model list) |
| No sound | Check Settings → "Speak answers out loud", turn off silent mode, and turn up the volume |
| Forgot PIN | On iPhone: delete Emmanuel from the home screen, then go to **Settings → Safari → Advanced → Website Data**, find `github.io` and delete it. Add it to the home screen again and create a new PIN (this also clears memory and settings) |

## Practice trading desk (demo money only)

Emmanuel starts trading by himself the first time you open the app. He trades a **$200 practice account** with fixed rules. No real money, no sign-up, no API key: prices come free from Binance's public market data.

**The rules Emmanuel follows**
- Bitcoin, Ethereum and Solana, 1-hour candles, buys only.
- Buys when the trend is up (EMA20 above EMA50) and price bounces back above EMA20.
- Stop loss 2 x ATR below entry, take profit at 2x the risk, risks 1% of the balance per trade, counts 0.1% fees.

**Challenge rules (like a prop firm):** pass at +10%, fail at -5% in one day or -10% in total.

**Say to Emmanuel:** "start trading", "stop trading", "trading status", "backtest my strategy", "reset trading account". Any other trading question goes to the AI, which can see your account and journal.

**Important**
- It only trades while the app is open (phones pause web apps in the background). Open it a few times a day; when you do, it catches up on stops and targets it missed, up to about a week back.
- Judge it only after **2+ months and 30+ trades**. Only consider paying for a real prop challenge if it stays profitable inside the rules for that long.
- Change the rules in `TRADE_SETTINGS` at the top of `trading.js`.

## MetaTrader 5 trading (laptop, demo only)

The `trader` folder has a Python program that connects Emmanuel's rules to MetaTrader 5 on your Windows laptop and trades your OANDA **demo** account. Setup steps are in [`trader/README.md`](trader/README.md).

## Focus coach (screen time, iPhone)

Emmanuel checks in every time you open TikTok or Instagram. He shows how many times you've opened them today and how much of your daily budget you've used (45 minutes to start). Then he asks you to **skip it** or **go for 5, 15 or 30 minutes**. Open **Focus** in Emmanuel to see today and the last 7 days, and to change your budget.

Web apps can't see or block other apps on iPhone, so this uses two free iPhone features:
- **Screen Time** does the real blocking.
- **Shortcuts** tells Emmanuel when you open an app.

### Step 1: Block with Screen Time (2 minutes)
1. iPhone **Settings → Screen Time → App Limits → Add Limit**.
2. Pick TikTok and Instagram, set a daily time (for example 45 minutes), and turn on **Block at End of Limit**.
3. For it to really work, ask someone you trust to set your **Screen Time passcode**.

### Step 2: Make the check-in automation (once per app)
In the **Shortcuts** app:
1. Tap **Automation** at the bottom, then **+** (or **New Automation**).
2. Choose **App**. Tap **Choose**, pick **TikTok**, tick **Is Opened**, and choose **Run Immediately**. Tap **Next**, then **New Blank Automation**.
3. Add these actions in this order (search each name in the action list):
   1. **Get File from Folder**: folder **Shortcuts**, file path `emmanuel-tiktok.txt`. Turn off **Error If Not Found**.
   2. **If**: *File* **has any value**
      - **Get Dates from Input**: *File*
      - **Get Time Between Dates**: from *Dates* to **Current Date**, in **Minutes**
      - **If**: *Time Between Dates* **is less than** `15` → **Stop This Shortcut** → **End If**
   3. **End If**
   4. **Date** (Current Date)
   5. **Save File**: save *Date* to **Shortcuts**, turn off **Ask Where to Save**, Subpath `emmanuel-tiktok.txt`, turn on **Overwrite If File Exists**.
   6. **Open URLs**: `https://alnaud.github.io/Emmanuel-/focus.html?app=tiktok`
4. Tap **Done**.
5. Do the same for Instagram, with `emmanuel-instagram.txt` and `?app=instagram`. You can also use `youtube`, `facebook`, `x` or `snapchat`.

The 15-minute wait in steps 2 and 5 matters. Opening TikTok from Emmanuel would otherwise start the automation again and bounce you back and forth.

### Talking to Emmanuel about it
- "How's my screen time today?"
- "Set my screen time budget to 30 minutes"
- Any other question, like "Was I on TikTok too much this week?", goes to the AI, which can see your check-ins.

**Good to know**
- The minutes are what you **chose** (5, 15 or 30), not exact usage. Screen Time in iPhone Settings has the exact numbers.
- Check-ins are saved in the browser that opens the link (your iPhone's default browser). Ask Emmanuel about them in that same browser.
