# applications/admin.py
from django.contrib import admin
from .models import Application

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('name', 'platform', 'is_active', 'created_at')
    readonly_fields = ('api_key',)  