import os
from dotenv import load_dotenv

# Load local environment variables from .env if present
load_dotenv()

# API Keys and Credentials
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GMAIL_USER = os.getenv("GMAIL_USER")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

# Gmail OAuth Credentials
GMAIL_CLIENT_ID = os.getenv("GMAIL_CLIENT_ID")
GMAIL_CLIENT_SECRET = os.getenv("GMAIL_CLIENT_SECRET")
GMAIL_REFRESH_TOKEN = os.getenv("GMAIL_REFRESH_TOKEN")

# RSS Feeds to monitor
RSS_FEEDS = {
    "Hacker News": os.getenv("FEED_HACKER_NEWS", "https://news.ycombinator.com/rss"),
    "TechCrunch AI": os.getenv("FEED_TECHCRUNCH_AI", "https://techcrunch.com/category/artificial-intelligence/feed/"),
    "InfoQ": os.getenv("FEED_INFOQ", "https://feed.infoq.com/"),
    "OpenAI Blog": os.getenv("FEED_OPENAI", "https://openai.com/news/rss.xml")
}

# Settings
TIMEZONE = os.getenv("TIMEZONE", "Asia/Ho_Chi_Minh")
MAX_EMAILS = int(os.getenv("MAX_EMAILS", "5"))
MAX_GITHUB_REPOS = int(os.getenv("MAX_GITHUB_REPOS", "5"))
MAX_NEWS_ITEMS = int(os.getenv("MAX_NEWS_ITEMS", "10"))
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

# Validate critical configs for running production code (but allow running with warning or raising error)
def validate_config():
    missing = []
    if not GROQ_API_KEY:
        missing.append("GROQ_API_KEY")
    if not GMAIL_USER:
        missing.append("GMAIL_USER")
    if not GMAIL_APP_PASSWORD:
        missing.append("GMAIL_APP_PASSWORD")
        
    if missing:
        raise ValueError(f"Missing required environment variables: {', '.join(missing)}")
