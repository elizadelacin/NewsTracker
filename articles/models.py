from django.db import models

class Article(models.Model):
    title = models.CharField(max_length=300)
    description = models.TextField(blank=True, null=True)
    url = models.URLField(unique=True)
    text = models.TextField(blank=True, null=True)        
    image_url = models.URLField(blank=True, null=True)    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title