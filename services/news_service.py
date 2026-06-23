import logging
import time
import socket
from datetime import datetime, timedelta, timezone
import feedparser
import config

logger = logging.getLogger(__name__)

# Set socket timeout to prevent feedparser from hanging indefinitely on slow servers
socket.setdefaulttimeout(10)

def fetch_rss_news():
    """
    Fetches news from various RSS feeds configured in config.py.
    Filters articles published within the last 36 hours.
    Returns a list of dicts: [{'title': ..., 'link': ..., 'summary': ..., 'source': ...}]
    """
    news_items = []
    now = datetime.now(timezone.utc)
    lookback_window = timedelta(hours=36)
    
    for source_name, feed_url in config.RSS_FEEDS.items():
        try:
            logger.info(f"Parsing feed: {source_name} ({feed_url})")
            feed = feedparser.parse(feed_url)
            
            # Check if parsing was successful
            if feed.bozo and not feed.entries:
                logger.warning(f"Bozo exception parsing {source_name}, but continuing if entries exist.")
                
            entries_processed = 0
            for entry in feed.entries:
                # Retrieve publication date
                published_time = None
                
                # Check different possible fields for date
                for date_field in ["published_parsed", "updated_parsed", "created_parsed"]:
                    parsed_struct = entry.get(date_field)
                    if parsed_struct:
                        try:
                            # Convert time.struct_time to utc datetime
                            published_time = datetime.fromtimestamp(time.mktime(parsed_struct), tz=timezone.utc)
                            break
                        except Exception:
                            pass
                
                # If we parsed a date, check if it's within the lookback window
                if published_time:
                    if (now - published_time) > lookback_window:
                        # Since feeds are usually sorted reverse-chronologically, we can stop early
                        # but some feeds might not be perfectly sorted, so we'll just skip this item.
                        continue
                else:
                    # Fallback: if there's no parseable publication date, limit to top 5 items of the feed
                    if entries_processed >= 5:
                        break
                
                title = entry.get("title", "No Title")
                link = entry.get("link", "")
                
                # Clean up summary / description
                summary = entry.get("summary") or entry.get("description") or ""
                import re
                summary = re.sub(r"<[^>]+>", "", summary)  # strip HTML tags
                summary = " ".join(summary.split())  # clean whitespace
                
                # Truncate summary if too long
                if len(summary) > 100:
                    summary = summary[:200] + "..."
                    
                news_items.append({
                    "title": title,
                    "link": link,
                    "summary": summary,
                    "source": source_name
                })
                entries_processed += 1
                
        except Exception as e:
            logger.error(f"Error parsing RSS feed {source_name}: {e}")
            
    logger.info(f"Successfully fetched {len(news_items)} news items total across feeds.")
    return news_items
