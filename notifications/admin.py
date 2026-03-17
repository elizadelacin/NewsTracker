from django.contrib import admin
from .models import Notification

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'article', 'created_at', 'seen')
    list_filter = ('seen', 'created_at')
    search_fields = ('message', 'user__username')