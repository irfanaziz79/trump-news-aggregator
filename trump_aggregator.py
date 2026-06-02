import requests
import feedparser
import os
import json
from datetime import datetime, timedelta
from collections import defaultdict
from urllib.parse import quote

# Telegram setup
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

def send_telegram_message(message):
    """Send message to Telegram"""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("❌ Missing Telegram credentials")
        return False
    
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    data = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "HTML"
    }
    
    try:
        response = requests.post(url, data=data, timeout=10)
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Telegram error: {e}")
        return False

def get_newsapi_results(query, api_key):
    """Fetch from NewsAPI"""
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": query,
        "sortBy": "publishedAt",
        "language": "en",
        "pageSize": 10,
        "apiKey": api_key
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            return response.json().get('articles', [])
    except Exception as e:
        print(f"❌ NewsAPI error: {e}")
    return []

def get_google_news_rss():
    """Fetch from Google News RSS (free, no API key needed)"""
    try:
        feed = feedparser.parse("https://news.google.com/rss/search?q=Trump&hl=en-US&gl=US&ceid=US:en")
        articles = []
        for entry in feed.entries[:15]:
            articles.append({
                'title': entry.get('title', ''),
                'url': entry.get('link', ''),
                'source': entry.get('source', {}).get('title', 'Google News'),
                'published': entry.get('published', ''),
                'description': entry.get('summary', '')
            })
        return articles
    except Exception as e:
        print(f"❌ Google News error: {e}")
    return []

def get_truth_social_posts():
    """Fetch Truth Social posts about Trump - using RSS or web scraping approach"""
    try:
        # Truth Social has limited
