import os
import feedparser
from src.utils.config_manager import ConfigManager
from urllib.parse import urlparse, parse_qs

def extract_real_url(google_url: str) -> str:
    parsed = urlparse(google_url)
    query_params = parse_qs(parsed.query)
    real_url = query_params.get("url", [None])[0]
    # print(f"locals from extract_real_url : {locals()}")
    return real_url

def fetch_rss_feed_urls(rss_url=None, verbose=False):
    ConfigManager.checkenv_var("RSS_FEED_URL")
    rss_url = rss_url if rss_url else ConfigManager.getenv_var("RSS_FEED_URL", compulsory=True)
    feed = feedparser.parse(rss_url)
    urls = [entry.link for entry in feed.entries]
    print(f"Fetched {len(urls)} URLs from RSS feed.")
    if urls and verbose:
        for entry in feed.entries:
            print("Title:", entry.title)
            # print("Link:", entry.link)
            print("Cleaned link : ", extract_real_url(entry.link))
            print("Published:", entry.published)
            # print("Summary:", entry.summary)
            print("-" * 40)
    return [extract_real_url(url) for url in urls if extract_real_url(url) is not None]