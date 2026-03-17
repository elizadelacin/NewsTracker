from django.db import models
from django.conf import settings
from articles.models import Article

class UserKeyword(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    keyword = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.keyword}"

    class Meta:
        unique_together = ('user', 'keyword')

class ArticleKeywordMatch(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    article = models.ForeignKey(Article, on_delete=models.CASCADE)
    user_keyword = models.ForeignKey(UserKeyword, on_delete=models.CASCADE)
    matched_at = models.DateTimeField(auto_now_add=True)
    notified = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} matched '{self.user_keyword.keyword}' in '{self.article.title}'"

    class Meta:
        unique_together = ('user', 'article', 'user_keyword')