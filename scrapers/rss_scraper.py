import json
import feedparser
from datetime import datetime


def fetch_rss():
    with open("data/sources.json", "r", encoding="utf-8") as f:
        sources = json.load(f)

    results = []

    for feed in sources.get("rss", []):
        url = feed.get("url")

        if not url:
            continue

        try:
            parsed = feedparser.parse(url)

            for entry in parsed.entries[:15]:
                results.append({
                    "type": "rss",
                    "category": feed.get("category", "rss"),
                    "title": entry.get("title", ""),
                    "source": feed.get("name", "RSS"),
                    "url": entry.get("link", ""),
                    "summary": entry.get("summary", "")[:300],
                    "found_at": datetime.now().isoformat()
                })

        except Exception as e:
            results.append({
                "type": "error",
                "category": "error",
                "title": feed.get("name", "RSS") + " okunamadı",
                "source": feed.get("name", "RSS"),
                "url": url,
                "summary": str(e),
                "found_at": datetime.now().isoformat()
            })

    return results