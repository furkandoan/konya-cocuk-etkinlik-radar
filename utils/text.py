import re


def clean_text(text):
    if not text:
        return ""
    return " ".join(text.split())


def count_matches(text, words):
    """
    Kelime/ifade eşleşmesi yapar.
    Hem tek kelime hem de iki kelimeli ifadeler için güvenli çalışır.
    """
    text = (text or "").lower()
    count = 0

    for word in words:
        word = word.lower().strip()
        if not word:
            continue

        pattern = r"(?<!\w)" + re.escape(word) + r"(?!\w)"
        if re.search(pattern, text, re.IGNORECASE):
            count += 1

    return count


def has_date_signal(text):
    text = (text or "").lower()

    patterns = [
        r"\b\d{1,2}\s+(ocak|şubat|subat|mart|nisan|mayıs|mayis|haziran|temmuz|ağustos|agustos|eylül|eylul|ekim|kasım|kasim|aralık|aralik)\b",
        r"\b\d{1,2}[./-]\d{1,2}[./-]\d{2,4}\b",
        r"\b(cumartesi|pazar|pazartesi|salı|sali|çarşamba|carsamba|perşembe|persembe|cuma)\b",
        r"\b\d{1,2}:\d{2}\b"
    ]

    return any(re.search(pattern, text, re.IGNORECASE) for pattern in patterns)