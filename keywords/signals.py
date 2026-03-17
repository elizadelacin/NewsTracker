from django.db.models.signals import post_save
from django.dispatch import receiver
import requests
from .models import ArticleKeywordMatch
from urllib.parse import urlparse

@receiver(post_save, sender=ArticleKeywordMatch)
def send_telegram_notification(sender, instance, created, **kwargs):
    if not created:
        return

    if instance.notified:
        return

    if not instance.user.telegram_chat_id:
        print("[SIGNAL] Chat ID yoxdur, skip")
        return

    token = "YOUR_BOT_TOKEN_HERE"  # ← BURAYA ÖZ BOT TOKENİNİ YAZ

    chat_id = instance.user.telegram_chat_id
    article = instance.article
    keyword = instance.user_keyword.keyword

    domain = urlparse(article.url).netloc.replace("www.", "")

    # Mesajı HTML formatında hazırlayırıq – link kliklənəndə açılır
    message = (
        f"📰 <b>YENİ MATCH TAPILDI!</b>\n\n"
        f"🔍 Açar söz: <b>{keyword}</b>\n"
        f"Başlıq: <b>{article.title}</b>\n"
        f"Sayt: {domain}\n"
        f"🔗 <a href=\"{article.url}\">Xəbəri aç</a>\n"
    )

    if article.description:
        message += f"\nQısa məzmun:\n{article.description[:220]}..."

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "HTML",
        "disable_web_page_preview": False,  # önizləmə aktiv olsun
    }

    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        print(f"[SIGNAL] UĞURLU: {response.status_code} - {response.text[:200]}")

        instance.notified = True
        instance.save(update_fields=['notified'])
        print("[SIGNAL] notified=True edildi")

    except Exception as e:
        print(f"[SIGNAL] Xəta: {e}")