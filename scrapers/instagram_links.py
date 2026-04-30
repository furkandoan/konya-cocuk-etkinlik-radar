import json


def generate_instagram_links():
    with open("data/sources.json", "r", encoding="utf-8") as f:
        sources = json.load(f)

    results = []

    for account in sources.get("instagram", []):
        results.append({
            "type": "instagram",
            "category": "instagram",
            "title": account["name"],
            "source": "Instagram kontrol listesi",
            "url": account["url"],
            "summary": "Manuel kontrol edilecek Instagram hesabı"
        })

    return results