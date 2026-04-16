import yfinance as yf

stock = yf.Ticker("AAPL")

# Price history
df = stock.history(period="3mo", interval="1d")
print(df.tail(5))

# Company info
info = stock.info
print(info.get("longName"))       # Apple Inc.
print(info.get("sector"))         # Technology
print(info.get("marketCap"))      # 2800000000000
print(info.get("industry"))       # Consumer Electronics