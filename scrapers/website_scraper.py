import json
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from urllib.parse import urljoin


KEYWORDS = [
    "çocuk", "cocuk", "etkinlik", "tiyatro", "atölye", "atolye",
    "workshop", "ücretsiz", "ucretsiz", "indirim", "kampanya",
    "fırsat", "firsat", "aile", "oyun", "bilim", "sanat", "müzik",
    "resim", "yarışma", "yarisma", "şenlik", "senlik", "festival",
    "konser", "gösteri", "gosteri", "sergi", "gezi", "tur",
    "duyuru", "haber", "kurs", "eğitim", "egitim"
]


NEGATIVE_KEYWORDS = [
    "ihale", "meclis", "imar", "vefat", "personel", "işçi", "isci",
    "başkan", "baskan", "protokol", "zabıta", "zabita", "ruhsat",
    "ilan", "encümen", "encumen"
]


def has_keyword(text):
    t = text.lower()
    return any(k in t for k in KEYWORDS)


def has_negative(text):
    t = text.lower()
    return any(k in t for k in NEGATIVE_KEYWORDS)


def infer_type(text):
    t = text.lower()

    if any(w in t for w in ["kampanya", "indirim", "fırsat", "firsat"]):
        return "campaign"

    if any(w in t for w in ["oyun alanı", "oyun alani", "kafe", "park", "mekan"]):
        return "place"

    if any(w in t for w in ["etkinlik", "tiyatro", "atölye", "atolye", "festival", "şenlik", "senlik", "konser", "gösteri", "gosteri"]):
        return "event"

    return "website"


def fetch_websites():
    with open("data/sources.json", "r", encoding="utf-8") as f:
        sources = json.load(f)

    results = []

    for site in sources.get("websites", []):
        url = site["url"]

        try:
            response = requests.get(
                url,
                timeout=12,
                headers={"User-Agent": "Mozilla/5.0"}
            )

            soup = BeautifulSoup(response.text, "html.parser")

            links = soup.find_all("a")

            for link in links:
                title = link.get_text(" ", strip=True)
                href = link.get("href")

                if not href:
                    continue

                full_url = urljoin(url, href)
                combined_text = f"{title} {full_url}"

                if not title or len(title) < 4:
                    continue

                if has_negative(combined_text):
                    continue

                if has_keyword(combined_text):
                    results.append({
                        "type": infer_type(combined_text),
                        "category": site.get("category", "website"),
                        "title": title,
                        "source": site["name"],
                        "url": full_url,
                        "summary": "Sayfa içinden bulunan ilgili link",
                        "found_at": datetime.now().isoformat()
                    })

        except Exception as e:
            results.append({
                "type": "error",
                "category": "error",
                "title": site["name"] + " okunamadı",
                "source": site["name"],
                "url": url,
                "summary": str(e),
                "found_at": datetime.now().isoformat()
            })

    return results