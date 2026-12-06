# analytics/admin.py
from django.contrib import admin
from .models import ActivityLog, APIRequestLog

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'user', 'action', 'application', 'ip_address')
    list_filter = ('action', 'application')

@admin.register(APIRequestLog)
class APIRequestLogAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'endpoint', 'method', 'status_code', 'response_time_ms', 'application')
    list_filter = ('method', 'status_code', 'application')