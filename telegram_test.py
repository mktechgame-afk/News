import requests
import time
from datetime import datetime
import pytz

# ================== YOUR KEYS ==================
ALPHA_API_KEY = "HNGEEN6GEGATN7SC"
NEWS_API_KEY = "3effe2cf40244ff8a4b3aa0f90ec4267"
BOT_TOKEN = "8755488405:AAEZcgiWS8E-8pGWvGgUj70Twb_2Mx2x1Z4"
CHAT_ID = "7855287576"

# ================== GLOBAL ==================
sent_news = set()
ist = pytz.timezone('Asia/Kolkata')

# ================== STOCK FUNCTION ==================
def get_stock_price(symbol):
    url = f"https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey={ALPHA_API_KEY}"
    
    try:
        data = requests.get(url).json()
        price = data["Global Quote"]["05. price"]
        change = data["Global Quote"]["10. change percent"]
        return f"{symbol}: ₹{price} ({change})"
    except:
        return f"{symbol}: Data not available"

# ================== NEWS FUNCTION ==================
def get_news():
    url = f"https://newsapi.org/v2/everything?q=business OR economy OR oil OR war OR inflation OR stock market&sortBy=publishedAt&apiKey={NEWS_API_KEY}"

    try:
        response = requests.get(url).json()
        articles = response.get("articles", [])

        new_headlines = []

        for article in articles:
            title = article["title"]

            # Filter important keywords
            if not any(word in title.lower() for word in ["oil", "war", "rbi", "inflation", "market", "stock"]):
                continue

            if title not in sent_news:
                sent_news.add(title)
                new_headlines.append(title)

            if len(new_headlines) == 10:
                break

        # Send only if new news exists
        if new_headlines:
            now = datetime.now(ist).strftime("%d %b %Y | %I:%M %p IST")

            message = f"⏰ {now}\n\n🚨 Breaking News (Top Updates)\n\n"

            for i, news in enumerate(new_headlines, start=1):
                message += f"{i}. {news}\n"

            # ================== STOCK DATA ==================
            message += "\n📊 Market Snapshot:\n"
            message += get_stock_price("RELIANCE.BSE") + "\n"
            message += get_stock_price("TCS.BSE") + "\n"
            message += get_stock_price("INFY.BSE") + "\n"

            # ================== SEND TELEGRAM ==================
            telegram_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

            requests.post(telegram_url, data={
                "chat_id": CHAT_ID,
                "text": message
            })

    except Exception as e:
        print("Error:", e)

# ================== MAIN LOOP ==================
def run_bot():
    while True:
        print("Checking news...")
        get_news()
        time.sleep(300)  # every 5 minutes

run_bot()