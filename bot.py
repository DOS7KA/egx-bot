import os
import requests
import time

# 🔐 بيانات من السيرفر (مش من الكود)
TOKEN = os.getenv("TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

SYMBOLS = {
    "EGX30": "^CASE30",
    "EGX70": "^CASE70",
    "EGX100": "^CASE100"
}

last_signal = {}

def send(msg):
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
        requests.post(url, data={"chat_id": CHAT_ID, "text": msg}, timeout=10)
    except:
        pass

def get_prices(symbol):
    try:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range=1d&interval=1m"
        r = requests.get(url, timeout=10)
        data = r.json()
        closes = data['chart']['result'][0]['indicators']['quote'][0]['close']
        return [c for c in closes if c]
    except:
        return []

# 📊 RSI
def rsi(prices, period=14):
    if len(prices) < period + 1:
        return None

    gains, losses = 0, 0
    for i in range(-period, -1):
        diff = prices[i+1] - prices[i]
        if diff > 0:
            gains += diff
        else:
            losses += abs(diff)

    if losses == 0:
        return 100

    rs = gains / losses
    return 100 - (100 / (1 + rs))

# 📈 Moving Average
def ma(prices, n):
    if len(prices) < n:
        return None
    return sum(prices[-n:]) / n

def analyze(name, prices):
    try:
        current = prices[-1]

        ma20 = ma(prices, 20)
        ma50 = ma(prices, 50)
        r = rsi(prices)

        if not ma20 or not ma50 or not r:
            return

        signal = None

        # 💣 فلترة احتراف
        if current > ma20 > ma50 and r < 35:
            signal = "BUY"

        elif current < ma20 < ma50 and r > 65:
            signal = "SELL"

        # 🚫 منع التكرار
        if signal and last_signal.get(name) != signal:
            msg = f"""
🔥 {signal} SIGNAL

📊 {name}
💰 Price: {current:.2f}
📈 MA20: {ma20:.2f}
📉 MA50: {ma50:.2f}
⚡ RSI: {r:.2f}

🤖 BOT PRO MAX
"""
            send(msg)
            last_signal[name] = signal

    except:
        pass

def main():
    while True:
        for name, symbol in SYMBOLS.items():
            prices = get_prices(symbol)
            if prices:
                analyze(name, prices)

        time.sleep(60)

if __name__ == "__main__":
    send("🚀 BOT STARTED SUCCESSFULLY")
    main()
