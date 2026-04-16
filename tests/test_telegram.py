from dotenv import load_dotenv
import os
import requests

load_dotenv()

def test_telegram():
    token = os.getenv("TELEGRAM_TOKEN")
    chat_id = os.getenv("CHAT_ID")

    if not token or not chat_id:
        print("ERROR: TELEGRAM_TOKEN or CHAT_ID missing from .env file.")
        print("Make sure your .env file looks like this:")
        print("  TELEGRAM_TOKEN=your_token_here")
        print("  CHAT_ID=your_chat_id_here")
        return

    print(f"Testing with token: {token[:10]}...")
    print(f"Testing with chat_id: {chat_id}")
    print("Sending test message to Telegram...")

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    response = requests.post(url, json={
        "chat_id": chat_id,
        "text": "✅ AlgoTrader setup successful! Your Telegram alerts are working.",
        "parse_mode": "HTML"
    })

    result = response.json()

    if result.get("ok"):
        print("\nSUCCESS: Message sent! Check your Telegram.")
    else:
        error = result.get("description", "Unknown error")
        print(f"\nFAILED: {error}")
        if "Unauthorized" in error:
            print("Fix: Your TELEGRAM_TOKEN is incorrect. Double-check it from BotFather.")
        elif "chat not found" in error:
            print("Fix: Your CHAT_ID is incorrect.")
            print("Go to https://web.telegram.org, click Saved Messages,")
            print("and copy the number after # in the URL.")

if __name__ == "__main__":
    test_telegram()