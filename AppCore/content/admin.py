# content/admin.py
from django.contrib import admin
from .models import Category, Post

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'application', 'created_at')

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'post_type', 'is_published', 'application', 'author', 'created_at')
    list_filter = ('post_type', 'is_published', 'application')
    search_fields = ('title',)