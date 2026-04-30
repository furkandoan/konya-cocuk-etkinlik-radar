import json

from utils.db import get_db, log_info
from utils.text import count_matches


def run_fast_filter():
    with open("data/keywords.json", "r", encoding="utf-8") as f:
        keywords = json.load(f)

    negative_words = keywords["negative"]

    conn = get_db()
    c = conn.cursor()

    c.execute("""
        SELECT url, title
        FROM candidates
        WHERE status = 'new'
    """)

    candidates = c.fetchall()

    passed = 0
    rejected = 0

    for row in candidates:
        text = f"{row['title']} {row['url']}".lower()
        negative_count = count_matches(text, negative_words)

        # Tek negatif kelimeyle eleme. En az 2 negatif sinyal varsa ele.
        if negative_count >= 2:
            c.execute(
                "UPDATE candidates SET status = 'rejected_fast' WHERE url = ?",
                (row["url"],)
            )
            rejected += 1
        else:
            c.execute(
                "UPDATE candidates SET status = 'passed_fast' WHERE url = ?",
                (row["url"],)
            )
            passed += 1

    conn.commit()
    conn.close()

    log_info(f"Hızlı filtre tamamlandı. Geçen: {passed}, elenen: {rejected}")