from django.contrib import admin
from .models import UserKeyword, ArticleKeywordMatch

@admin.register(UserKeyword)
class UserKeywordAdmin(admin.ModelAdmin):
    list_display = ('user', 'keyword', 'created_at')
    search_fields = ('keyword', 'user__username')
    list_filter = ('created_at',)


@admin.register(ArticleKeywordMatch)
class ArticleKeywordMatchAdmin(admin.ModelAdmin):
    list_display = (
        'user', 
        'get_keyword',         
        'article', 
        'matched_at', 
        'notified'
    )
    list_filter = ('notified', 'matched_at')
    search_fields = ('user_keyword__keyword', 'article__title')
    readonly_fields = ('matched_at',)   

    @admin.display(ordering='user_keyword__keyword', description='Açar söz')
    def get_keyword(self, obj):
        return obj.user_keyword.keyword if obj.user_keyword else '-'