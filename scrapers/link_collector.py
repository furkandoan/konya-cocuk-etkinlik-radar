import json
from datetime import datetime
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from utils.db import get_db, log_info, log_error
from utils.text import clean_text


DISCOVERY_WORDS = [
    "duyuru",
    "haber",
    "etkinlik",
    "etkinlikler",
    "kampanya",
    "atölye",
    "atolye",
    "tiyatro",
    "festival",
    "şenlik",
    "senlik",
    "çocuk",
    "cocuk",
    "bilim",
    "kültür",
    "kultur",
    "sanat",
    "kurs",
    "eğitim",
    "egitim",
    "sergi",
    "konser"
]


SKIP_EXTENSIONS = [
    ".pdf",
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".gif",
    ".zip",
    ".rar",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx"
]


def should_skip_url(url):
    lower = url.lower()

    if any(lower.endswith(ext) for ext in SKIP_EXTENSIONS):
        return True

    if lower.startswith("mailto:") or lower.startswith("tel:"):
        return True

    return False


def looks_like_candidate(title, url):
    text = f"{title} {url}".lower()

    # Sadece "haber" veya "duyuru" geçti diye alma.
    weak_words = ["haber", "duyuru", "duyurular"]

    strong_words = [
        "etkinlik", "etkinlikler", "kampanya", "atölye", "atolye",
        "tiyatro", "festival", "şenlik", "senlik", "çocuk", "cocuk",
        "bilim", "sanat", "kurs", "eğitim", "egitim", "sergi",
        "konser", "imza", "masal", "drama"
    ]

    if any(word in text for word in strong_words):
        return True

    # Haber/duyuru tek başına yeterli değil.
    if any(word in text for word in weak_words):
        return False

    return False

def should_skip_by_navigation(title, url, skip_titles, skip_url_parts):
    title_lower = (title or "").lower().strip()
    url_lower = (url or "").lower()

    if title_lower in skip_titles:
        return True

    if any(part in url_lower for part in skip_url_parts):
        return True

    # Çok kısa ve kişi adı gibi duran başlıkları ele:
    # Örnek: "Duran ÇETİN", "Fatma TUTAK"
    words = title.split()
    if 2 <= len(words) <= 4:
        uppercase_like = sum(1 for w in words if w.isupper() or w.istitle())
        if uppercase_like >= len(words) and not looks_like_candidate(title, url):
            return True

    return False

def normalize_url(url):
    parsed = urlparse(url)
    clean = parsed._replace(fragment="")
    return clean.geturl()


def collect_links():
    with open("data/sources.json", "r", encoding="utf-8") as f:
        config = json.load(f)
    with open("data/keywords.json", "r", encoding="utf-8") as f:
        keywords = json.load(f)

    skip_titles = keywords.get("skip_titles", [])
    skip_url_parts = keywords.get("skip_url_parts", [])

    conn = get_db()
    c = conn.cursor()

    added_count = 0
    seen_count = 0

    for source in config["sources"]:
        log_info(f"Kaynak taranıyor: {source['name']}")

        try:
            response = requests.get(
                source["url"],
                timeout=15,
                headers={
                    "User-Agent": "Mozilla/5.0"
                }
            )

            soup = BeautifulSoup(response.text, "html.parser")

            for a in soup.find_all("a"):
                title = clean_text(a.get_text(" ", strip=True))
                href = a.get("href")

                if not href or not title or len(title) < 5:
                    continue

                full_url = urljoin(source["url"], href)
                full_url = normalize_url(full_url)

                if should_skip_url(full_url):
                    continue

                if should_skip_by_navigation(title, full_url, skip_titles, skip_url_parts):
                    continue

                if not looks_like_candidate(title, full_url):
                    continue

                c.execute("SELECT url FROM candidates WHERE url = ?", (full_url,))
                if c.fetchone():
                    seen_count += 1
                    continue

                c.execute("""
                    INSERT INTO candidates (
                        url, title, source_name, source_type,
                        trust, weight, status, found_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    full_url,
                    title,
                    source["name"],
                    source["type"],
                    source["trust"],
                    source.get("weight_multiplier", 1.0),
                    "new",
                    datetime.now().isoformat()
                ))

                added_count += 1

        except Exception as e:
            log_error(f"Link toplama hatası: {source['name']} - {e}")

    conn.commit()
    conn.close()

    log_info(f"Link toplama tamamlandı. Yeni: {added_count}, zaten vardı: {seen_count}")