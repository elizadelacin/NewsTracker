from django.apps import AppConfig

class KeywordsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'keywords'

    def ready(self):
        import keywords.signals  
        print("[KEYWORDS APP] Signals yükləndi")  