from django.conf import settings
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    application = models.ForeignKey('applications.Application', on_delete=models.CASCADE, related_name='categories',)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'categories'
        unique_together = ('application', 'name')
        ordering = ['name']

    def __str__(self):
        return self.name


class Post(models.Model):
    class PostType(models.TextChoices):
        POST = 'post', 'Post'
        BANNER = 'banner', 'Banner'
        ANNOUNCEMENT = 'announcement', 'Announcement'

    title = models.CharField(max_length=200)
    body = models.TextField(blank=True)
    post_type = models.CharField(max_length=20, choices=PostType.choices, default=PostType.POST)
    image = models.ImageField(upload_to='posts/', null=True, blank=True)
    is_published = models.BooleanField(default=False)
    published_at = models.DateTimeField(null=True, blank=True)
    category = models.ForeignKey(Category, null=True, blank=True, on_delete=models.SET_NULL, related_name='posts')
    application = models.ForeignKey('applications.Application', on_delete=models.CASCADE, related_name='posts')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name='posts')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title