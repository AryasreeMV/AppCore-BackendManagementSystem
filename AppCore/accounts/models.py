from django.contrib.auth.models import AbstractUser
from django.db import models

# Create your models here.


# class Category(models.Model):
#     name = models.CharField(max_length=100)
#     description = models.TextField(blank=True)

#     def __str__(self):
#         return self.name


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'admin', 'Admin'
        CONTENT_MANAGER = 'content_manager', 'Content Manager'
        USER = 'user', 'User'
        
    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        SUSPENDED = 'suspended', 'Suspended'

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.USER)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
    application = models.ForeignKey(
        'applications.Application', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='users')

    def save(self, *args, **kwargs):
        print('USER ROLE IS >>>>>>', self.role )
        if self.is_superuser:
            self.role = self.Role.ADMIN                  # superusers are always admins
        self.is_active = self.status == self.Status.ACTIVE  # suspended users cannot log in
        super().save(*args, **kwargs)

    def __str__(self):
        return self.username
