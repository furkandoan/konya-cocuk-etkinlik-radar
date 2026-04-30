import time
from datetime import datetime

import requests
from bs4 import BeautifulSoup

from utils.db import get_db, log_info, log_error
from utils.text import clean_text


def read_pages():
    conn = get_db()
    c = conn.cursor()

    c.execute("""
        SELECT url, title, source_name
        FROM candidates
        WHERE status = 'passed_fast'
    """)

    rows = c.fetchall()

    read_count = 0
    error_count = 0

    for row in rows:
        url = row["url"]
        title = row["title"]

        log_info(f"Sayfa okunuyor: {row['source_name']} - {title[:60]}")

        try:
            time.sleep(1.5)

            response = requests.get(
                url,
                timeout=15,
                headers={
                    "User-Agent": "Mozilla/5.0"
                }
            )

            soup = BeautifulSoup(response.text, "html.parser")

            page_title = soup.title.get_text(" ", strip=True) if soup.title else title

            for tag in soup(["script", "style", "nav", "footer", "header"]):
                tag.decompose()

            body_text = clean_text(soup.get_text(" ", strip=True))

            c.execute("""
                INSERT OR REPLACE INTO pages (
                    url, page_title, text, read_at
                )
                VALUES (?, ?, ?, ?)
            """, (
                url,
                page_title,
                body_text[:6000],
                datetime.now().isoformat()
            ))

            c.execute(
                "UPDATE candidates SET status = 'read' WHERE url = ?",
                (url,)
            )

            read_count += 1

        except Exception as e:
            c.execute(
                "UPDATE candidates SET status = 'error' WHERE url = ?",
                (url,)
            )
            log_error(f"Sayfa okuma hatası: {url} - {e}")
            error_count += 1

    conn.commit()
    conn.close()

    log_info(f"Sayfa okuma tamamlandı. Okunan: {read_count}, hata: {error_count}")