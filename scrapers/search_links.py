import json
from urllib.parse import quote_plus


def generate_search_links():
    with open("data/sources.json", "r", encoding="utf-8") as f:
        sources = json.load(f)

    results = []

    for query in sources.get("searches", []):
        results.append({
            "type": "search",
            "category": "search",
            "title": query,
            "source": "Google Search",
            "url": "https://www.google.com/search?q=" + quote_plus(query),
            "summary": "Hazır Google araması"
        })

    return results