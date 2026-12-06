import secrets
from django.db import models


def generate_key():
    return 'ak_live_' + secrets.token_hex(16)


class Application(models.Model):
    name = models.CharField(max_length=100, unique=True)
    platform = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)
    api_key = models.CharField(max_length=64, unique=True, default=generate_key, editable=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def regenerate_key(self):
        self.api_key = generate_key()
        self.save(update_fields=['api_key'])

    def __str__(self):
        return self.name