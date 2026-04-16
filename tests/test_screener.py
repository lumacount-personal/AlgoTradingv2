import pandas as pd
import numpy as np
from dotenv import load_dotenv
import os, requests

load_dotenv()

# Mock Data
def send_telegram(message):
    url = f"https://api.telegram.org/bot{os.getenv('TELEGRAM_TOKEN')}/sendMessage"
    response = requests.post(url, json={
        "chat_id": os.getenv("CHAT_ID"),
        "text": message,
        "parse_mode": "HTML"
    })
    print(response.json())

def mock_momentum_alert():
    # Fake stock info
    mock_stocks = [
        {
            "ticker": "NVDA",
            "name": "NVIDIA Corporation",
            "sector": "Technology",
            "market_cap": 2_100_000_000_000,
            "close": 876.40,
            "ma50": 812.30,
            "rsi": 58.3,
            "macd": 0.842,
            "macd_signal": 0.631,
        },
        {
            "ticker": "AMD",
            "name": "Advanced Micro Devices",
            "sector": "Technology",
            "market_cap": 245_300_000_000,
            "close": 152.80,
            "ma50": 141.20,
            "rsi": 54.7,
            "macd": 1.203,
            "macd_signal": 0.987,
        },
        {
            "ticker": "AAPL",
            "name": "Apple Inc.",
            "sector": "Technology",
            "market_cap": 2_800_000_000_000,
            "close": 189.50,
            "ma50": 178.90,
            "rsi": 61.2,
            "macd": 0.541,
            "macd_signal": 0.320,
        },
    ]

    for stock in mock_stocks:
        cap = stock["market_cap"]
        cap_str = f"${cap/1e9:.1f}B" if cap > 1e9 else f"${cap/1e6:.0f}M"

        msg = (
            f"<b>Momentum Alert</b>\n"
            f"<b>{stock['name']}</b> ({stock['ticker']})\n"
            f"Sector: {stock['sector']}\n"
            f"Market cap: {cap_str}\n\n"
            f"RSI: {stock['rsi']}\n"
            f"MACD cross: {stock['macd']} > {stock['macd_signal']}\n"
            f"Price: ${stock['close']} (above 50MA: ${stock['ma50']})"
        )

        print(f"Sending alert for {stock['ticker']}...")
        send_telegram(msg)

mock_momentum_alert()