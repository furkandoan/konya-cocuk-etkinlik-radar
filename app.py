from utils.db import init_db, log_info
from scrapers.link_collector import collect_links
from scrapers.fast_filter import run_fast_filter
from scrapers.page_reader import read_pages
from scrapers.classifier import classify_pages
from build_site import build_html


def main():
    init_db()

    log_info("=== SÜREÇ BAŞLADI ===")

    log_info("1. Linkler toplanıyor")
    collect_links()

    log_info("2. Hızlı filtre çalışıyor")
    run_fast_filter()

    log_info("3. Sayfalar okunuyor")
    read_pages()

    log_info("4. İçerikler sınıflandırılıyor")
    classify_pages()

    log_info("5. HTML admin paneli oluşturuluyor")
    build_html()

    log_info("=== SÜREÇ TAMAMLANDI ===")


if __name__ == "__main__":
    main()