import re
from datetime import datetime, date


MONTHS = {
    "ocak": 1,
    "şubat": 2,
    "subat": 2,
    "mart": 3,
    "nisan": 4,
    "mayıs": 5,
    "mayis": 5,
    "haziran": 6,
    "temmuz": 7,
    "ağustos": 8,
    "agustos": 8,
    "eylül": 9,
    "eylul": 9,
    "ekim": 10,
    "kasım": 11,
    "kasim": 11,
    "aralık": 12,
    "aralik": 12
}


def extract_dates(text):
    text = (text or "").lower()
    found = []
    current_year = datetime.now().year

    # 21.02.2026 / 21-02-2026 / 21/02/2026
    numeric_pattern = r"\b(\d{1,2})[./-](\d{1,2})(?:[./-](\d{2,4}))?\b"

    for match in re.finditer(numeric_pattern, text):
        day = int(match.group(1))
        month = int(match.group(2))
        year_raw = match.group(3)

        year = current_year
        if year_raw:
            year = int(year_raw)
            if year < 100:
                year += 2000

        try:
            found.append(date(year, month, day))
        except ValueError:
            pass

    # 21 Şubat / 21 Şubat 2026 / 21 Şubatta / 21 Şubat'ta
    text_pattern = r"\b(\d{1,2})\s+(ocak|şubat|subat|mart|nisan|mayıs|mayis|haziran|temmuz|ağustos|agustos|eylül|eylul|ekim|kasım|kasim|aralık|aralik)(?:['’]?(?:da|de|ta|te))?(?:\s+(\d{4}))?\b"

    for match in re.finditer(text_pattern, text):
        day = int(match.group(1))
        month_name = match.group(2)
        year_raw = match.group(3)

        month = MONTHS.get(month_name)
        year = int(year_raw) if year_raw else current_year

        try:
            found.append(date(year, month, day))
        except ValueError:
            pass

    # 21 – 22 Şubat / 21-22 Şubat / 21 - 22 Şubat 2026
    range_text_pattern = r"\b(\d{1,2})\s*[–—-]\s*(\d{1,2})\s+(ocak|şubat|subat|mart|nisan|mayıs|mayis|haziran|temmuz|ağustos|agustos|eylül|eylul|ekim|kasım|kasim|aralık|aralik)(?:\s+(\d{4}))?\b"

    for match in re.finditer(range_text_pattern, text):
        day1 = int(match.group(1))
        day2 = int(match.group(2))
        month_name = match.group(3)
        year_raw = match.group(4)

        month = MONTHS.get(month_name)
        year = int(year_raw) if year_raw else current_year

        for day in [day1, day2]:
            try:
                found.append(date(year, month, day))
            except ValueError:
                pass

    return found


def is_expired_event(text):
    dates = extract_dates(text)

    if not dates:
        return False

    today = datetime.now().date()

    # Etkinlik aralığı varsa en son tarihi esas al.
    latest_date = max(dates)

    return latest_date < today