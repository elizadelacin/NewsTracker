import feedparser
import requests
from bs4 import BeautifulSoup
from celery import shared_task
from articles.models import Article
from keywords.models import UserKeyword, ArticleKeywordMatch

@shared_task
def fetch_and_store_articles():
    rss_url = "http://newsrss.bbc.co.uk/rss/newsonline_world_edition/americas/rss.xml"
    # Alternativ (daha stabil): "https://feeds.bbci.co.uk/news/world/us_and_canada/rss.xml"

    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

    print("[SCRAPER] RSS yüklənir...")

    try:
        response = requests.get(rss_url, headers=headers, timeout=15)
        response.raise_for_status()
    except Exception as e:
        print(f"[SCRAPER XƏTA] RSS yüklənmədi: {e}")
        return

    feed = feedparser.parse(response.content)
    print(f"[SCRAPER] Tapılan xəbər sayı: {len(feed.entries)}")

    for entry in feed.entries[:20]:  
        link = entry.get('link')
        if not link:
            continue

        if Article.objects.filter(url=link).exists():
            print(f"[SCRAPER] Artıq var, keçilir: {link}")
            continue

        title, description, text_content, image_url = get_article_data(link)

        print(f"[SCRAPER] Başlıq: {title}")
        print(f"[SCRAPER] Qısa: {description[:150]}..." if description else "[SCRAPER] Description yoxdur")
        print(f"[SCRAPER] Şəkil: {image_url}")

        if not title or len(text_content) < 100:
            print(f"[SCRAPER] Keyfiyyətsiz məqalə, keçilir: {link}")
            continue

        article, created = Article.objects.get_or_create(
            url=link,
            defaults={
                'title': title,
                'description': description,
                'text': text_content,
                'image_url': image_url,
            }
        )

        if not created:
            print(f"[SCRAPER] Artıq mövcuddur (yenilənmədən keçildi): {title}")
            continue

        print(f"[SCRAPER] Yeni məqalə yaradıldı: {title}")

        search_text = " ".join([
            (title or "").lower(),
            (description or "").lower(),
            (text_content or "").lower()
        ])

        matched_count = 0
        keywords = UserKeyword.objects.select_related('user').all()

        for kw in keywords:
            if kw.keyword.lower() in search_text:
                ArticleKeywordMatch.objects.get_or_create(
                    user=kw.user,
                    article=article,
                    user_keyword=kw,
                    defaults={'notified': False}
                )
                matched_count += 1
                print(f"[MATCH] Tapıldı: '{kw.keyword}' → {kw.user.username}")

        if matched_count > 0:
            print(f"[SCRAPER] {matched_count} match tapıldı → Signal vasitəsilə Telegram göndəriləcək")

    print("[SCRAPER] Bütün məqalələr yoxlandı. Bitdi.")

def get_article_data(url):
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    try:
        response = requests.get(url, headers=headers, timeout=12)
        response.raise_for_status()
    except Exception as e:
        print(f"[GET DATA XƏTA] {url}: {e}")
        return "", "", "", ""

    soup = BeautifulSoup(response.text, "html.parser")

    
    title = soup.title.string.strip() if soup.title else ""

    meta_desc = soup.find("meta", attrs={"name": "description"})
    description = meta_desc["content"].strip() if meta_desc and "content" in meta_desc.attrs else ""

    og_image = soup.find("meta", property="og:image")
    image_url = og_image["content"] if og_image and "content" in og_image.attrs else ""

    text_content = ""
    article_body = soup.find("article") or soup.find("div", class_="article-body") or soup.find("div", id="article-body")
    if article_body:
        text_content = article_body.get_text(separator=" ", strip=True)
    else:
        paragraphs = soup.find_all("p")
        text_content = " ".join(p.get_text(strip=True) for p in paragraphs if len(p.get_text(strip=True)) > 30)

    return title, description, text_content, image_url