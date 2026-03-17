from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User 

class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'telegram_chat_id', 'is_staff', 'is_superuser')
    search_fields = ('username', 'email')
    ordering = ('username',)

    fieldsets = UserAdmin.fieldsets + (
        ('Əlavə məlumatlar', {'fields': ('telegram_chat_id',)}),
    )
    

admin.site.register(User, CustomUserAdmin)