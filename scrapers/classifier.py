import json
from datetime import datetime

from utils.db import get_db, log_info
from utils.text import count_matches, has_date_signal
from utils.date_utils import is_expired_event, extract_dates


LOCAL_SOURCE_TYPES = [
    "municipality",
    "event",
    "culture",
    "science",
    "theatre",
    "venue",
    "mall",
    "district",
    "district_event",
    "course",
    "tech",
    "sports",
    "education",
    "workshop"
]

NATIONAL_SOURCE_TYPES = [
    "ticket"
]

CAMPAIGN_SOURCE_TYPES = [
    "campaign_auto"
]

CHILD_BRAND_HINTS = [
    "ebebek",
    "e-bebek",
    "civil",
    "toyzz",
    "çelikkayalar",
    "celikkayalar",
    "konya bilim merkezi",
    "bilim merkezi"
]


def is_child_brand_source(source_name):
    source_name = (source_name or "").lower()
    return any(brand in source_name for brand in CHILD_BRAND_HINTS)


def has_child_relevance(child_score, product_score, source_name):
    if child_score > 0:
        return True

    if product_score > 0:
        return True

    if is_child_brand_source(source_name):
        return True

    return False


def choose_category(event_score, campaign_score, place_score, child_score, product_score, source_type):
    if source_type in CAMPAIGN_SOURCE_TYPES:
        return "campaign"

    if campaign_score >= max(event_score, place_score) and campaign_score > 0:
        return "campaign"

    if place_score >= max(event_score, campaign_score) and place_score > 0:
        return "place"

    if event_score > 0:
        return "event"

    if child_score > 0 or product_score > 0:
        return "family"

    return "irrelevant"


def classify_pages():
    with open("data/keywords.json", "r", encoding="utf-8") as f:
        kw = json.load(f)

    conn = get_db()
    c = conn.cursor()

    c.execute("""
        SELECT
            c.url,
            c.trust,
            c.weight,
            c.source_name,
            c.source_type,
            p.page_title,
            p.text
        FROM candidates c
        JOIN pages p ON c.url = p.url
        WHERE c.status = 'read'
    """)

    rows = c.fetchall()

    classified_count = 0
    saved_count = 0
    rejected_count = 0

    for row in rows:
        source_type = row["source_type"]
        source_name = row["source_name"] or ""
        full_text = f"{row['page_title']} {row['text']}".lower()

        hard_negative_count = count_matches(full_text, kw.get("hard_negative", []))
        negative_count = count_matches(full_text, kw.get("negative", []))

        child_score = count_matches(full_text, kw.get("positive_child", [])) * 14
        product_score = count_matches(full_text, kw.get("product_family", [])) * 12
        event_score = count_matches(full_text, kw.get("positive_event", [])) * 9
        campaign_score = count_matches(full_text, kw.get("positive_campaign", [])) * 10
        place_score = count_matches(full_text, kw.get("positive_place", [])) * 8
        local_score = count_matches(full_text, kw.get("local_keywords", []))

        is_local = local_score > 0
        child_related = has_child_relevance(child_score, product_score, source_name)

        # Gate 1: ağır negatif varsa direkt ele
        if hard_negative_count > 0:
            category = "irrelevant"
            final_score = 0
            reasons = [f"{hard_negative_count} ağır negatif sinyal"]

            c.execute("""
                INSERT OR REPLACE INTO results (
                    url, category, score, reasons, classified_at
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                row["url"],
                category,
                final_score,
                ", ".join(reasons),
                datetime.now().isoformat()
            ))

            c.execute("UPDATE candidates SET status = 'classified' WHERE url = ?", (row["url"],))
            rejected_count += 1
            classified_count += 1
            continue

        # Gate 2: ulusal ticket kaynaklarında Konya şartı
        # campaign_auto kaynaklarında Konya şartı yok; ürün kampanyaları ulusal olabilir.
        if source_type in NATIONAL_SOURCE_TYPES and not is_local:
            category = "irrelevant"
            final_score = 0
            reasons = ["ulusal kaynakta Konya/ilçe sinyali yok"]

            c.execute("""
                INSERT OR REPLACE INTO results (
                    url, category, score, reasons, classified_at
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                row["url"],
                category,
                final_score,
                ", ".join(reasons),
                datetime.now().isoformat()
            ))

            c.execute("UPDATE candidates SET status = 'classified' WHERE url = ?", (row["url"],))
            rejected_count += 1
            classified_count += 1
            continue

        # Gate 3: çocuk/aile/ürün ilgisi yoksa ele
        # Yerel belediye/kültür kaynaklarında bile çocuk/aile ilgisi arıyoruz.
        if not child_related:
            category = "irrelevant"
            final_score = 0
            reasons = ["çocuk/aile/ürün ilgisi bulunamadı"]

            c.execute("""
                INSERT OR REPLACE INTO results (
                    url, category, score, reasons, classified_at
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                row["url"],
                category,
                final_score,
                ", ".join(reasons),
                datetime.now().isoformat()
            ))

            c.execute("UPDATE candidates SET status = 'classified' WHERE url = ?", (row["url"],))
            rejected_count += 1
            classified_count += 1
            continue

        expired = is_expired_event(full_text)
        dates_found = extract_dates(full_text)
        date_score = 10 if has_date_signal(full_text) else 0
        trust_score = min(int(row["trust"]) // 10, 10)

        source_bonus = 0

        if source_type in CAMPAIGN_SOURCE_TYPES:
            source_bonus += 12

        if source_type in LOCAL_SOURCE_TYPES:
            source_bonus += 5

        if source_type in NATIONAL_SOURCE_TYPES and is_local:
            source_bonus += 5

        category = choose_category(
            event_score,
            campaign_score,
            place_score,
            child_score,
            product_score,
            source_type
        )

        base_score = (
            child_score
            + product_score
            + event_score
            + campaign_score
            + place_score
            + date_score
            + trust_score
            + source_bonus
        )

        if is_local:
            base_score += 8

        if is_child_brand_source(source_name):
            base_score += 10

        # Normal negatifler puan kırsın ama ağır negatif kadar öldürücü olmasın.
        if negative_count == 1:
            penalty = 15
        elif negative_count >= 2:
            penalty = 35
        else:
            penalty = 0

        weighted_score = base_score * float(row["weight"])
        final_score = int(weighted_score - penalty)
        final_score = max(0, min(final_score, 100))

        if expired:
            category = "expired"
            final_score = min(final_score, 20)

        if category == "irrelevant":
            final_score = min(final_score, 30)

        reasons = []

        if child_score > 0:
            reasons.append("çocuk/aile sinyali")
        if product_score > 0:
            reasons.append("çocuk ürünü sinyali")
        if is_child_brand_source(source_name):
            reasons.append("çocuk/aile markası")
        if is_local:
            reasons.append("yerel sinyal")
        if event_score > 0:
            reasons.append("etkinlik sinyali")
        if campaign_score > 0:
            reasons.append("kampanya/fırsat sinyali")
        if place_score > 0:
            reasons.append("mekan/aktivite sinyali")
        if date_score > 0:
            reasons.append("tarih/saat sinyali")
        if source_bonus > 0:
            reasons.append("kaynak tipi avantajı")
        if penalty > 0:
            reasons.append(f"-{penalty} puan negatif ceza")
        if dates_found:
            reasons.append("tarih bulundu")
        if expired:
            reasons.append("geçmiş tarihli olabilir")

        c.execute("""
            INSERT OR REPLACE INTO results (
                url, category, score, reasons, classified_at
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            row["url"],
            category,
            final_score,
            ", ".join(reasons),
            datetime.now().isoformat()
        ))

        c.execute("UPDATE candidates SET status = 'classified' WHERE url = ?", (row["url"],))

        classified_count += 1

        if final_score >= 50 and category not in ["irrelevant", "expired"]:
            saved_count += 1
        else:
            rejected_count += 1

    conn.commit()
    conn.close()

    log_info(
        f"Sınıflandırma tamamlandı. Toplam: {classified_count}, kaliteli aday: {saved_count}, elenen: {rejected_count}"
    )