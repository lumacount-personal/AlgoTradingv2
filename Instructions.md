# AlgoTrader — Setup Guide

> Follow each step in order. Run the test at the end of each step before moving on.
> If something fails, the error messages will tell you exactly what to fix.

---

## Step 1: Check Your Python Version

Open your terminal and run:

```bash
python3 --version
```

**What version do you have?**

- **A) Python 3.13.x** — perfect, move to Step 2
- **B) Python 3.12.x** — also fine, move to Step 2
- **C) Python 3.14.x** — you need to install 3.13 (see below)
- **D) Python not found** — install Python 3.13 from [python.org](https://www.python.org/downloads/)

### If you chose C — install Python 3.13 via Homebrew:

```bash
brew install python@3.13
```

---

## Step 2: Create a Virtual Environment

In your terminal, navigate to the project folder and run:

```bash
cd path/to/AlgoTrader
python3.13 -m venv .venv
source .venv/bin/activate
```

**You should see** `(.venv)` at the start of your terminal prompt.

**Are you seeing it?**

- **A) Yes, I see (.venv)** — move to Step 3
- **B) No, nothing changed** — make sure you ran `source .venv/bin/activate` not just the first command

---

## Step 3: Install Dependencies

With your virtual environment active, run:

```bash
pip install -r requirements.txt
```

This installs everything the project needs. It may take a minute or two.

**Did it complete without errors?**

- **A) Yes, all installed** — move to Step 4
- **B) Error about numba** — you are on Python 3.14 which is not yet supported. Go back to Step 1 and install 3.13
- **C) pip not found** — make sure your virtual environment is active (Step 2)

---

## Step 4: Create Your Telegram Bot

You need two things: a **Bot Token** and a **Chat ID**. Follow these exactly.

### Get your Bot Token

1. Open Telegram on your phone or desktop
2. Search for **@BotFather** (it has a blue verified checkmark)
3. Tap **Start**
4. Send the message: `/newbot`
5. BotFather asks for a name — type anything, e.g. `Stock Alerts`
6. BotFather asks for a username — must end in `bot`, e.g. `mystockalerts_bot`
7. BotFather replies with your token — it looks like: `7743920183:AAFxxxxxxxxxxxxx`
8. **Copy and save that token**

> Wait 30–60 seconds after creating the bot before testing. Telegram needs a moment to activate it.

### Get your Chat ID

1. Go to **[web.telegram.org](https://web.telegram.org)** in your browser
2. Log in with your phone number
3. In the left sidebar, click **Saved Messages**
4. Look at the URL bar — it will look like: `https://web.telegram.org/z/#1234567890`
5. **The number after the `#` is your Chat ID** — copy it

---

## Step 5: Create Your `.env` File

In the root of the project, create a file called `.env` (no other extension):

```
TELEGRAM_TOKEN=your_token_here
CHAT_ID=your_chat_id_here
```

**Rules:**
- No quotes around the values
- No spaces around the `=`
- Replace `your_token_here` and `your_chat_id_here` with your actual values

**Example:**
```
TELEGRAM_TOKEN=7743920183:AAFxxxxxxxxxxxxx
CHAT_ID=1234567890
```

> Your `.env` file is already in `.gitignore` — it will never be committed to GitHub.

---

## Step 6: Test Your Telegram Credentials

Run the Telegram test:

```bash
python tests/test_telegram.py
```

**What do you see?**

- **A) "SUCCESS: Message sent! Check your Telegram."** — move to Step 7
- **B) "FAILED: Unauthorized"** — your `TELEGRAM_TOKEN` is wrong. Go back to BotFather and copy it again carefully
- **C) "FAILED: chat not found"** — your `CHAT_ID` is wrong. Go back to Step 4 and get it from web.telegram.org
- **D) "TELEGRAM_TOKEN or CHAT_ID missing"** — your `.env` file is not set up correctly, check Step 5

> If you just created the bot, wait 60 seconds and try again. New bots sometimes return a bad request on the first attempt.

---

## Step 7: Test the Stock Data

Run the stock data test:

```bash
python tests/stock_data.py
```

This fetches real data from Yahoo Finance for a sample stock and prints the indicators.

**What do you see?**

- **A) A table of prices and RSI values prints** — move to Step 8
- **B) Empty dataframe or error** — Yahoo Finance may be rate limiting you, wait 30 seconds and try again
- **C) ModuleNotFoundError** — your virtual environment is not active, run `source .venv/bin/activate`

---

## Step 8: Run the Mock Screener Test

This fires a fake alert to your Telegram so you can see exactly what the messages look like:

```bash
python tests/test_screener.py
```

You should receive 2–3 Telegram messages with mock stock data.

**What do you see?**

- **A) Messages arrived on Telegram** — everything is working, move to Step 9
- **B) No messages but no error** — check that your `.env` values are correct
- **C) Error** — paste the error into Claude and ask for help

---

## Step 9: Configure Your Watchlist

Open `main.py` and find the `TECH_WATCHLIST` variable near the top:

```python
TECH_WATCHLIST = [
    "AAPL", "MSFT", "NVDA", "AMD", "META",
    "GOOGL", "AMZN", "TSM", "AVGO", "ORCL",
    "CRM", "ADBE", "QCOM", "INTC", "MU"
]
```

**Would you like to customize this?**

- **A) Keep the default tech watchlist** — no changes needed
- **B) Add or remove tickers** — edit the list, using valid Yahoo Finance ticker symbols
- **C) Pull all S&P 500 tech stocks automatically** — ask Claude: *"How do I dynamically pull all S&P 500 technology sector tickers using yfinance?"*

---

## Step 10: Customize Your Momentum Strategy

The screener alerts when a stock hits **3 out of 4** momentum signals:

| Signal | Condition | What it means |
|---|---|---|
| RSI | Between 50–70 | Positive momentum, not overbought |
| MACD | Just crossed above signal line | Momentum turning bullish |
| Price vs 50MA | Price above 50-day average | Stock is in an uptrend |
| Volume | 20% above average volume | Institutional buying confirmed |

**Want to adjust the sensitivity?**

- **A) Keep 3/4 signals (recommended)** — no changes needed
- **B) Make it stricter — only alert on 4/4** — change `score >= 3` to `score >= 4` in `main.py`
- **C) Cast a wider net — alert on 2/4** — change `score >= 3` to `score >= 2` in `main.py`
- **D) Customize the strategy entirely** — ask Claude: *"Help me modify the momentum_score function in main.py to use [your strategy]"*

---

## Step 11: Run the Screener

```bash
python main.py
```

The screener will:
- Wait until market hours (9:30am–4:00pm Eastern Time, Monday–Friday)
- Scan every stock in your watchlist every **1 minute**
- Send a Telegram alert when 3 or more momentum signals are met
- Suppress duplicate alerts for the same stock for **4 hours**

You will see output like:
```
Screener started. Waiting for market hours (9:30am–4pm ET)...
[09:31:00] Scanning 15 stocks...
  AAPL: 2/4 signals
  NVDA: 3/4 signals  ← alert sent
  AMD: 1/4 signals
```

**Press `Ctrl+C` to stop the screener.**

---

## Running on a Mac mini (Always On)

To have the screener start automatically on boot and run in the background, you will set it up as a `launchd` service. Ask Claude:

> *"Help me set up main.py as a launchd service on my Mac mini so it runs automatically on boot and restarts if it crashes."*

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `Bad Request: chat not found` | Get your Chat ID from web.telegram.org → Saved Messages → URL |
| `Unauthorized` | Re-copy your Bot Token from BotFather |
| `numba` install error | You are on Python 3.14 which is not supported — install Python 3.13 and recreate your venv |
| `ModuleNotFoundError` | Run `source .venv/bin/activate` then `pip install -r requirements.txt` |
| No alerts during market hours | Lower threshold to `score >= 2` or add more tickers to watchlist |
| Screener runs but no Telegram message | Check `.env` file — no quotes, no spaces around `=` |
| Yahoo Finance rate limit error | Add `time.sleep(1)` between tickers in `run_screener()` |

---

## Getting Help

If you get stuck on any step, open a new Claude conversation and say:

> *"I am setting up the AlgoTrader momentum screener. I am on Step [X] and getting this error: [paste error here]. Here is my project structure: main.py, tests/stock_data.py, tests/test_screener.py, tests/test_telegram.py, .env, requirements.txt"*

Claude will help you fix it step by step.