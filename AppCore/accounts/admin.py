from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

# Register your models here.

@admin.register
class CustomUserAdmin(User):
    list_display = ('username', 'email', 'role', 'status', 'application')
    list_filter = ('role', 'status', 'application')
    fieldsets = UserAdmin.fieldsets + (('AppCore', {'fields': ('role', 'status', 'application')}),)
    add_fieldsets = UserAdmin.add_fieldsets + (('AppCore', {'fields': ('email', 'role', 'status', 'application')}),)