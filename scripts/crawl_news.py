#!/usr/bin/env python3
"""Fetch public Google News RSS results for Busan Fireworks Festival."""
import json
import os
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

QUERY = '"부산불꽃축제" OR "부산 세계불꽃축제"'
RSS_URL = "https://news.google.com/rss/search?" + urllib.parse.urlencode({
    "q": QUERY, "hl": "ko", "gl": "KR", "ceid": "KR:ko"
})
OUT = Path(os.environ.get("NEWS_OUTPUT", "data/news.json"))
REQ = urllib.request.Request(RSS_URL, headers={"User-Agent": "Mozilla/5.0 (compatible; BusanFestivalDashboard/1.0)"})

def main():
    with urllib.request.urlopen(REQ, timeout=25) as response:
        root = ET.fromstring(response.read())
    channel = root.find("channel")
    items = [] if channel is None else channel.findall("item")
    articles = []
    seen = set()
    for item in items:
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        pub = (item.findtext("pubDate") or "").strip()
        source_el = item.find("source")
        source = (source_el.text or "").strip() if source_el is not None else "Google News"
        if not title or not link or link in seen:
            continue
        seen.add(link)
        try:
            published = parsedate_to_datetime(pub).astimezone(timezone.utc).isoformat()
        except (TypeError, ValueError, OverflowError):
            published = ""
        articles.append({
            "title": title,
            "url": link,
            "source": source,
            "published_at": published,
            "published_label": pub
        })
        if len(articles) >= 30:
            break
    OUT.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "query": QUERY,
        "source": "Google News RSS",
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "count": len(articles),
        "articles": articles
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(articles)} articles to {OUT}")

if __name__ == "__main__":
    main()
