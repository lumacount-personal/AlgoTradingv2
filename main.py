import yfinance as yf
import pandas_ta as ta
import requests
import sqlite3
import os
import time
from datetime import datetime
from dotenv import load_dotenv
import pytz

load_dotenv()

TECH_WATCHLIST = [
    "AAPL", "MSFT", "NVDA", "AMD", "META",
    "GOOGL", "AMZN", "TSM", "AVGO", "ORCL",
    "CRM", "ADBE", "QCOM", "INTC", "MU"
]

ET = pytz.timezone("America/New_York")

# ── Database ──────────────────────────────────────────────
def init_db():
    conn = sqlite3.connect("alerts.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            ticker TEXT,
            condition TEXT,
            score INTEGER,
            alerted_at TEXT
        )
    """)
    conn.commit()
    conn.close()

def already_alerted(ticker, condition):
    conn = sqlite3.connect("alerts.db")
    row = conn.execute(
        """SELECT 1 FROM alerts
           WHERE ticker=? AND condition=?
           AND alerted_at > datetime('now','-4 hours')""",
        (ticker, condition)
    ).fetchone()
    conn.close()
    return row is not None

def log_alert(ticker, condition, score):
    conn = sqlite3.connect("alerts.db")
    conn.execute(
        "INSERT INTO alerts VALUES (?,?,?,?)",
        (ticker, condition, score, datetime.now())
    )
    conn.commit()
    conn.close()

# ── Telegram ──────────────────────────────────────────────
def send_telegram(message):
    url = f"https://api.telegram.org/bot{os.getenv('TELEGRAM_TOKEN')}/sendMessage"
    try:
        response = requests.post(url, json={
            "chat_id": os.getenv("CHAT_ID"),
            "text": message,
            "parse_mode": "HTML"
        }, timeout=10)
        return response.ok
    except Exception as e:
        print(f"Telegram error: {e}")
        return False

# ── Market hours check ────────────────────────────────────
def is_market_open():
    now = datetime.now(ET)
    if now.weekday() >= 5:  # Saturday or Sunday
        return False
    market_open = now.replace(hour=9, minute=30, second=0, microsecond=0)
    market_close = now.replace(hour=16, minute=0, second=0, microsecond=0)
    return market_open <= now <= market_close

# ── Momentum scoring ──────────────────────────────────────
def momentum_score(ticker):
    try:
        stock = yf.Ticker(ticker)
        df = stock.history(period="6mo", interval="1d")

        if df.empty or len(df) < 50:
            return None, None, None

        df.ta.rsi(length=14, append=True)
        df.ta.macd(append=True)

        latest = df.iloc[-1]
        prev = df.iloc[-2]

        rsi = latest.get("RSI_14")
        macd = latest.get("MACD_12_26_9")
        macd_signal = latest.get("MACDs_12_26_9")
        prev_macd = prev.get("MACD_12_26_9")
        prev_macd_signal = prev.get("MACDs_12_26_9")
        close = latest["Close"]
        volume = latest["Volume"]

        info = stock.info
        avg_volume = info.get("averageVolume", 1)
        ma50 = info.get("fiftyDayAverage")
        name = info.get("longName", ticker)
        sector = info.get("sector", "N/A")
        cap = info.get("marketCap", 0)
        cap_str = f"${cap/1e9:.1f}B" if cap > 1e9 else f"${cap/1e6:.0f}M"

        score = 0
        reasons = []

        if rsi and 50 < rsi < 70:
            score += 1
            reasons.append(f"RSI healthy at {rsi:.1f}")

        if macd and macd_signal and prev_macd and prev_macd_signal:
            if macd > macd_signal and prev_macd < prev_macd_signal:
                score += 1
                reasons.append(f"MACD bullish crossover")

        if ma50 and close > ma50:
            score += 1
            reasons.append(f"Price ${close:.2f} above 50MA (${ma50:.2f})")

        if avg_volume and volume > avg_volume * 1.2:
            score += 1
            reasons.append(f"Volume surge ({volume/avg_volume:.1f}x avg)")

        return score, reasons, {
            "name": name,
            "sector": sector,
            "cap_str": cap_str,
            "close": close,
            "rsi": rsi
        }

    except Exception as e:
        print(f"  Error fetching {ticker}: {e}")
        return None, None, None

# ── Main screener ─────────────────────────────────────────
def run_screener():
    now = datetime.now(ET).strftime("%H:%M:%S")
    print(f"\n[{now}] Scanning {len(TECH_WATCHLIST)} stocks...")

    for ticker in TECH_WATCHLIST:
        score, reasons, meta = momentum_score(ticker)

        if score is None:
            continue

        print(f"  {ticker}: {score}/4 signals")

        if score >= 3:
            condition = f"momentum_{score}"
            if not already_alerted(ticker, condition):
                bullets = "\n".join(f"• {r}" for r in reasons)
                msg = (
                    f"<b>Momentum Alert — {score}/4 signals</b>\n"
                    f"<b>{meta['name']}</b> ({ticker})\n"
                    f"Sector: {meta['sector']} | Cap: {meta['cap_str']}\n\n"
                    f"{bullets}"
                )
                if send_telegram(msg):
                    log_alert(ticker, condition, score)
                    print(f"  Alert sent for {ticker}")

# ── Entry point ───────────────────────────────────────────
if __name__ == "__main__":
    init_db()
    print("Screener started. Waiting for market hours (9:30am–4pm ET)...")

    while True:
        if is_market_open():
            run_screener()
            time.sleep(60)  # wait 1 minute
        else:
            now = datetime.now(ET)
            print(f"[{now.strftime('%H:%M:%S')}] Market closed — checking again in 1 min")
            time.sleep(60)