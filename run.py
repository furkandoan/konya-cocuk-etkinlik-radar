import json
from datetime import datetime

from scrapers.rss_scraper import fetch_rss
from scrapers.website_scraper import fetch_websites
from scrapers.search_links import generate_search_links
from scrapers.instagram_links import generate_instagram_links


def remove_duplicates(items):
    seen = set()
    unique = []

    for item in items:
        url = item.get("url", "").strip()

        if not url:
            continue

        if url in seen:
            continue

        seen.add(url)
        unique.append(item)

    return unique


def main():
    all_results = []

    all_results.extend(fetch_rss())
    all_results.extend(fetch_websites())
    all_results.extend(generate_search_links())
    all_results.extend(generate_instagram_links())

    all_results = remove_duplicates(all_results)

    data = {
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "count": len(all_results),
        "items": all_results
    }

    with open("data/results.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"{len(all_results)} sonuç bulundu.")


if __name__ == "__main__":
    main()