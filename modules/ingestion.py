import re
import feedparser
from datetime import datetime
from modules.database import insert_article


def strip_html(text):
    """Remove all HTML tags and decode entities."""
    if not text:
        return ""
    clean = re.sub(r'<[^>]+>', ' ', text)
    clean = re.sub(r'&nbsp;', ' ', clean)
    clean = re.sub(r'&amp;', '&', clean)
    clean = re.sub(r'&lt;', '<', clean)
    clean = re.sub(r'&gt;', '>', clean)
    clean = re.sub(r'&quot;', '"', clean)
    clean = re.sub(r'&#\d+;', '', clean)
    clean = re.sub(r'\s+', ' ', clean).strip()
    return clean


def fetch_feed(feed_url):
    feed = feedparser.parse(feed_url)
    articles = []
    for entry in feed.entries:
        title = entry.get("title", "No Title")
        content = strip_html(entry.get("summary", entry.get("description", "")))
        source = entry.get("source", {}).get("title", feed.feed.get("title", "Unknown"))
        url = entry.get("link", "")
        published = entry.get("published", entry.get("updated", ""))
        if published:
            try:
                published_date = datetime(*entry.published_parsed[:6]).strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            except (TypeError, AttributeError):
                published_date = published
        else:
            published_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        articles.append({
            "title": title,
            "content": content,
            "source": source,
            "url": url,
            "published_date": published_date,
        })
    return articles


def fetch_google_news_keyword(keyword):
    url = f"https://news.google.com/rss/search?q={keyword}&hl=en&gl=US&ceid=US:en"
    return fetch_feed(url)


def ingest_feeds(feed_dict):
    total_new = 0
    for name, url in feed_dict.items():
        articles = fetch_feed(url)
        for article in articles:
            result = insert_article(
                article["title"],
                article["content"],
                article["source"],
                article["url"],
                article["published_date"],
            )
            if result:
                total_new += 1
    return total_new


def ingest_keyword(keyword):
    articles = fetch_google_news_keyword(keyword)
    count = 0
    for article in articles:
        result = insert_article(
            article["title"],
            article["content"],
            article["source"],
            article["url"],
            article["published_date"],
        )
        if result:
            count += 1
    return count
